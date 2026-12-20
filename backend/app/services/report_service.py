from datetime import datetime, timedelta, timezone
from io import BytesIO

from sqlalchemy import and_, case, func, select

from app.models import Attempt, Certificate, InstructorSchool, Quiz, School, User

from . import admin_service
from .common import ServiceError


def evaluation(school_id, user, db):
    # A window function keeps the earliest attempt per student/module/kind.
    rank = (
        func.row_number()
        .over(
            partition_by=(Attempt.user_id, Quiz.module_id, Quiz.kind),
            order_by=(Attempt.created_at, Attempt.id),
        )
        .label("rank")
    )
    first = (
        select(Attempt.user_id, Quiz.module_id, Quiz.kind, Attempt.score, rank).join(
            Quiz, Quiz.id == Attempt.quiz_id
        )
    ).cte("ranked_attempts")
    per_student = (
        select(
            first.c.user_id,
            first.c.module_id,
            func.max(case((first.c.kind == "PRE", first.c.score))).label("pre_score"),
            func.max(case((first.c.kind == "POST", first.c.score))).label("post_score"),
        )
        .join(User, User.id == first.c.user_id)
        .where(first.c.rank == 1, User.role == "STUDENT")
    )
    if school_id is not None:
        per_student = per_student.where(User.school_id == school_id)
    per_student = per_student.group_by(first.c.user_id, first.c.module_id).cte(
        "per_student"
    )
    paired = and_(
        per_student.c.pre_score.is_not(None), per_student.c.post_score.is_not(None)
    )
    result = select(
        per_student.c.module_id,
        func.count().label("participants"),
        func.count().filter(paired).label("paired_participants"),
        func.avg(per_student.c.pre_score).label("mean_pre"),
        func.avg(per_student.c.post_score).label("mean_post"),
        func.avg(per_student.c.post_score - per_student.c.pre_score)
        .filter(paired)
        .label("mean_gain"),
    )
    result = result.group_by(per_student.c.module_id).order_by(per_student.c.module_id)
    return [dict(row) for row in db.execute(result).mappings()]


# ---------------------------------------------------------------------------
# Laporan ringkasan sekolah, siswa, dan sertifikat (dashboard + ekspor Excel).
# `scope` dari dependencies.school_scope: None = Admin Pusat, daftar id = sekolah pembina.
# ---------------------------------------------------------------------------

WIB = timezone(timedelta(hours=7))
STATUSES = ("APPROVED", "PENDING", "REJECTED")
NO_SCHOOL = "(Tanpa sekolah)"


def _school_filter(scope, requested):
    """Daftar id sekolah yang dilaporkan (None = semua); boleh dipersempit ke satu sekolah wewenang."""
    if requested is None:
        return scope
    if scope is not None and requested not in scope:
        raise ServiceError(403, "Sekolah ini bukan wewenang Anda")
    return [requested]


def _mean(values):
    return round(sum(values) / len(values), 1) if values else None


def _scores(db, user_ids):
    """Per siswa: rata-rata PRE (percobaan pertama) dan rata-rata POST terbaik, per kuis."""
    first_pre, best_post = {}, {}
    rows = db.execute(
        select(Attempt.user_id, Attempt.quiz_id, Quiz.kind, Attempt.score)
        .join(Quiz, Quiz.id == Attempt.quiz_id)
        .where(Attempt.user_id.in_(user_ids))
        .order_by(Attempt.created_at, Attempt.id)
    )
    for uid, qid, kind, score in rows:
        if kind == "PRE":
            first_pre.setdefault(uid, {}).setdefault(qid, score)
        elif kind == "POST":
            best = best_post.setdefault(uid, {})
            best[qid] = max(best.get(qid, score), score)
    return {
        uid: (_mean(list(first_pre.get(uid, {}).values())), _mean(list(best_post.get(uid, {}).values())))
        for uid in user_ids
    }


def collect(db, scope, requested_school=None):
    school_ids = _school_filter(scope, requested_school)
    if requested_school is not None and db.get(School, requested_school) is None:
        raise ServiceError(404, "Sekolah tidak ditemukan")
    schools = {s.id: s for s in db.scalars(select(School).order_by(School.name, School.id))}
    students = admin_service.members(db, "", 1_000_000, 0, school_ids)["items"]
    scores = _scores(db, [s["id"] for s in students])
    for s in students:
        s["school_name"] = schools[s["school_id"]].name if s["school_id"] in schools else NO_SCHOOL
        s["mean_pre"], s["mean_post"] = scores[s["id"]]

    certificates = select(Certificate, User.username, User.school_id).join(User, User.id == Certificate.user_id)
    if school_ids is not None:
        certificates = certificates.where(User.school_id.in_(school_ids))
    certs = []
    for cert, username, sid in db.execute(certificates.order_by(Certificate.issued_at.desc(), Certificate.id.desc())):
        certs.append({c.key: getattr(cert, c.key) for c in Certificate.__table__.columns} |
                     {"username": username, "school_id": sid,
                      "school_name": schools[sid].name if sid in schools else NO_SCHOOL})

    instructors = {}
    for uid, sid in db.execute(select(User.id, User.school_id).where(User.role == "INSTRUCTOR", User.active.is_(True))):
        instructors.setdefault(sid, set()).add(uid)
    for uid, sid in db.execute(select(InstructorSchool.user_id, InstructorSchool.school_id).join(User, User.id == InstructorSchool.user_id).where(User.active.is_(True))):
        instructors.setdefault(sid, set()).add(uid)

    summary = []
    shown = [s for s in schools.values() if school_ids is None or s.id in school_ids]
    for school in shown:
        mine = [s for s in students if s["school_id"] == school.id]
        my_certs = [c for c in certs if c["school_id"] == school.id]
        summary.append({
            "school_id": school.id, "school_name": school.name, "city": school.city, "active": school.active,
            "instructors": len(instructors.get(school.id, ())),
            "students": len(mine),
            "active_students": sum(1 for s in mine if s["active"] and s["registration_status"] == "APPROVED"),
            "mean_progress": _mean([s["total_progress"] for s in mine]),
            "mean_pre": _mean([s["mean_pre"] for s in mine if s["mean_pre"] is not None]),
            "mean_post": _mean([s["mean_post"] for s in mine if s["mean_post"] is not None]),
            **{f"certificates_{k.lower()}": sum(1 for c in my_certs if c["status"] == k) for k in STATUSES},
        })
    return {"schools": summary, "students": students, "certificates": certs}


def summary(db, scope, requested_school=None):
    data = collect(db, scope, requested_school)
    totals = {
        "schools": len(data["schools"]),
        "students": len(data["students"]),
        **{f"certificates_{k.lower()}": sum(1 for c in data["certificates"] if c["status"] == k) for k in STATUSES},
    }
    return {"totals": totals, "schools": data["schools"]}


def _local(value):
    # Excel tidak menyimpan zona waktu: tulis dalam WIB tanpa info zona.
    if isinstance(value, datetime):
        value = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
        return value.astimezone(WIB).replace(tzinfo=None)
    return value


def _sheet(book, title, headers, rows, first=False):
    from openpyxl.styles import Font

    sheet = book.active if first else book.create_sheet()
    sheet.title = title
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    for row in rows:
        sheet.append([_local(v) for v in row])
        for cell in sheet[sheet.max_row]:
            if isinstance(cell.value, str):
                # Teks yang diawali '=' tetap teks, bukan rumus (mencegah formula injection).
                cell.data_type = "s"
            elif isinstance(cell.value, datetime):
                cell.number_format = "dd-mm-yyyy hh:mm"
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions  # tombol filter/urut di baris judul
    for column in sheet.columns:
        width = max(len(str(c.value)) if c.value is not None else 0 for c in column)
        sheet.column_dimensions[column[0].column_letter].width = min(max(width + 2, 10), 50)


def export_xlsx(db, scope, requested_school=None):
    from openpyxl import Workbook

    data = collect(db, scope, requested_school)
    book = Workbook()
    status = {"APPROVED": "Disetujui", "PENDING": "Menunggu", "REJECTED": "Ditolak"}
    _sheet(book, "Ringkasan Sekolah",
           ["Sekolah", "Kota", "Aktif", "Pembina", "Siswa", "Siswa aktif", "Rata-rata progres (%)",
            "Rata-rata PRE", "Rata-rata POST", "Sertifikat disetujui", "Sertifikat menunggu", "Sertifikat ditolak"],
           [[s["school_name"], s["city"], "Ya" if s["active"] else "Tidak", s["instructors"], s["students"],
             s["active_students"], s["mean_progress"], s["mean_pre"], s["mean_post"],
             s["certificates_approved"], s["certificates_pending"], s["certificates_rejected"]]
            for s in data["schools"]], first=True)
    _sheet(book, "Siswa",
           ["Nama", "Username", "Email", "Sekolah", "Status akun", "Aktif", "XP", "Progres PP (%)",
            "Progres ASB (%)", "Progres KR (%)", "Progres KK (%)", "Progres total (%)", "Rata-rata PRE", "Rata-rata POST",
            "Terakhir belajar", "Terdaftar"],
           [[s["display_name"], s["username"], s["email"], s["school_name"], status.get(s["registration_status"], s["registration_status"]),
             "Ya" if s["active"] else "Tidak", s["xp"], s["progress"]["PP"], s["progress"]["ASB"],
             s["progress"]["KR"], s["progress"]["KK"], s["total_progress"], s["mean_pre"], s["mean_post"],
             s["last_learning_at"], s["created_at"]] for s in data["students"]])
    _sheet(book, "Sertifikat",
           ["Kode", "Nama", "Username", "Sekolah", "Modul", "Kuis", "Nilai", "Status", "Terbit",
            "Diputuskan", "Catatan"],
           [[c["code"], c["display_name"], c["username"], c["school_name"], c["module_title"], c["quiz_title"],
             c["score"], status.get(c["status"], c["status"]), c["issued_at"], c["reviewed_at"], c["note"]]
            for c in data["certificates"]])
    out = BytesIO()
    book.save(out)
    return out.getvalue()
