from datetime import timezone
from sqlalchemy import select, func, or_
from app.models import (Attempt, Badge, Certificate, InstructorSchool, Lesson, Material, MaterialProgress, Module, Progress, Question,
                        Quiz, QuizRun, Topic, User, UserBadge)
from .common import record, require, ServiceError, transactional


def account_out(user):
    return {k: getattr(user, k) for k in ("id", "username", "display_name", "email", "role", "active", "registration_status", "created_at", "school_id", "xp")}


def accounts(db, q, status, limit, offset, school_id=None):
    """Akun siswa; school_id = daftar id sekolah yang boleh dilihat, None = semua (Admin Pusat)."""
    query = select(User).where(User.role == "STUDENT")
    if school_id is not None:
        query = query.where(User.school_id.in_(school_id))
    if q:
        query = query.where(or_(User.display_name.icontains(q, autoescape=True), User.username.icontains(q, autoescape=True), User.email.icontains(q, autoescape=True)))
    if status:
        query = query.where(User.registration_status == status)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.scalars(query.order_by(User.created_at.desc(), User.id.desc()).limit(limit).offset(offset))
    return {"items": [account_out(u) for u in rows], "total": total, "limit": limit, "offset": offset}


@transactional
def registration(uid, data, db, school_id=None):
    query = select(User).where(User.id == uid)
    if school_id is not None:
        # Siswa sekolah lain diperlakukan tidak ada, supaya keberadaan akunnya tidak bocor.
        query = query.where(User.role == "STUDENT", User.school_id.in_(school_id))
    user = require(db.scalar(query.with_for_update()))
    if user.role != "STUDENT":
        raise ServiceError(409, "Persetujuan pendaftaran hanya untuk siswa")
    user.registration_status = data.status
    user.active = data.status == "APPROVED"
    db.flush()
    return account_out(user)


def content(db):
    # Admin-only metadata tree, including drafts; never expose password hashes or quiz answers.
    return {
        "topics": [record(t) for t in db.scalars(select(Topic).order_by(Topic.position, Topic.id))],
        "modules": [record(m) for m in db.scalars(select(Module).order_by(Module.topic_id, Module.level))],
        "lessons": [record(l) for l in db.scalars(select(Lesson).order_by(Lesson.module_id, Lesson.position))],
        "quizzes": [record(q) for q in db.scalars(select(Quiz).order_by(Quiz.module_id, Quiz.id))],
    }


def materials(db, lid, limit, offset):
    require(db.get(Lesson, lid))
    query = select(Material).where(Material.lesson_id == lid)
    return {"items": [record(m) for m in db.scalars(query.order_by(Material.position, Material.id).limit(limit).offset(offset))],
            "total": db.scalar(select(func.count()).select_from(query.subquery())), "limit": limit, "offset": offset,
            "next_position": (db.scalar(select(func.max(Material.position)).where(Material.lesson_id == lid)) or 0) + 1}


def overview(db):
    count = lambda model, *conditions: db.scalar(select(func.count()).select_from(model).where(*conditions))
    return {"students": count(User, User.role == "STUDENT"),
            "pending": count(User, User.role == "STUDENT", User.registration_status == "PENDING"),
            "materials": count(Material), "active_questions": count(Question, Question.active.is_(True)),
            "published_modules": count(Module, Module.status == "PUBLISHED"),
            "pending_certificates": count(Certificate, Certificate.status == "PENDING")}


def members(db, q, limit, offset, school_id=None):
    accounts_page = accounts(db, q, None, limit, offset, school_id)
    # Progress is completed published lessons / published lessons, per topic and overall.
    lesson_topics = list(db.execute(select(Lesson.id, Topic.code).join(Module, Module.id == Lesson.module_id).join(Topic, Topic.id == Module.topic_id).where(Module.status == "PUBLISHED")))
    lesson_ids = {lid for lid, code in lesson_topics}
    totals = {code: sum(c == code for _, c in lesson_topics) for code in ("PP", "ASB", "KR", "KK")}
    uids = [u["id"] for u in accounts_page["items"]]
    # Beberapa kueri untuk semua siswa sekaligus (bukan 5 kueri per siswa)
    done_by = {}
    for uid, lid in db.execute(select(Progress.user_id, Progress.lesson_id).where(Progress.user_id.in_(uids))):
        done_by.setdefault(uid, set()).add(lid)
    last = {}
    for column, owner in ((Progress.completed_at, Progress.user_id), (MaterialProgress.opened_at, MaterialProgress.user_id),
                          (MaterialProgress.completed_at, MaterialProgress.user_id), (Attempt.created_at, Attempt.user_id)):
        for uid, t in db.execute(select(owner, func.max(column)).where(owner.in_(uids)).group_by(owner)):
            if t:
                t = t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t
                last[uid] = max(last.get(uid, t), t)
    for user in accounts_page["items"]:
        uid = user["id"]
        done = done_by.get(uid, set()) & lesson_ids
        user["progress"] = {code: round(100 * sum(lid in done and c == code for lid, c in lesson_topics) / total) if total else 0 for code, total in totals.items()}
        user["total_progress"] = round(100 * len(done) / len(lesson_ids)) if lesson_ids else 0
        user["last_learning_at"] = last.get(uid)
    return accounts_page


def workspace(db):
    # Complete admin workspace for the supplied UI's local search/filter/pagination.
    return dict(content(db), members=members(db, "", 1000000, 0)["items"],
                registrations=accounts(db, "", None, 1000000, 0)["items"],
                materials=[record(m) for m in db.scalars(select(Material).order_by(Material.id))],
                questions=[record(q) for q in db.scalars(select(Question).where(Question.active.is_(True)).order_by(Question.id))],
                archived_questions=[record(q) for q in db.scalars(select(Question).where(Question.active.is_(False)).order_by(Question.id.desc()))],
                admins=_staff(db))


def _staff(db):
    """Akun staf; pembina disertai semua sekolah wewenangnya (utama + tambahan)."""
    extra = {}
    for uid, sid in db.execute(select(InstructorSchool.user_id, InstructorSchool.school_id)):
        extra.setdefault(uid, []).append(sid)
    rows = []
    for u in db.scalars(select(User).where(User.role != "STUDENT").order_by(User.id)):
        item = account_out(u)
        if u.role == "INSTRUCTOR":
            item["school_ids"] = sorted({*extra.get(u.id, []), *([u.school_id] if u.school_id else [])})
        rows.append(item)
    return rows


def editable_admin_module(db, mid, withdraw):
    row = require(db.scalar(select(Module).where(Module.id == mid).with_for_update()))
    if row.status == "PUBLISHED":
        if not withdraw:
            raise ServiceError(409, "Konfirmasi tarik dari publikasi sebelum mengubah materi terbit")
        row.status = "DRAFT"
        row.reviewed_by = None
        row.review_note = None
    elif row.status not in ("DRAFT", "REJECTED"):
        raise ServiceError(409, "Modul sedang ditinjau")
    return row


@transactional
def edit_material(aid, data, withdraw, db):
    mat = require(db.get(Material, aid))
    lesson = require(db.get(Lesson, mat.lesson_id))
    editable_admin_module(db, lesson.module_id, withdraw)
    if db.scalar(select(Material.id).where(Material.lesson_id == mat.lesson_id, Material.position == data.position, Material.id != mat.id)):
        raise ServiceError(409, "Urutan materi sudah dipakai")
    for k, v in data.model_dump(mode="json").items():
        setattr(mat, k, v)
    db.flush()
    return record(mat)


@transactional
def delete_material(aid, withdraw, db, force=False):
    mat = require(db.get(Material, aid))
    lesson = require(db.get(Lesson, mat.lesson_id))
    # Progres baca siswa tidak boleh hilang diam-diam: admin wajib mengonfirmasi (force) lebih dulu.
    if not force and db.scalar(select(MaterialProgress.id).where(MaterialProgress.material_id == aid).limit(1)):
        raise ServiceError(409, "Materi ini sudah dibuka siswa. Menghapusnya juga menghapus progres baca materi ini")
    editable_admin_module(db, lesson.module_id, withdraw)
    db.delete(mat)
    db.flush()


@transactional
def create_material(lid, data, withdraw, db):
    lesson = require(db.get(Lesson, lid))
    editable_admin_module(db, lesson.module_id, withdraw)
    if db.scalar(select(Material.id).where(Material.lesson_id == lid, Material.position == data.position)):
        raise ServiceError(409, "Urutan materi sudah dipakai")
    mat = Material(lesson_id=lid, **data.model_dump(mode="json"))
    db.add(mat)
    db.flush()
    return record(mat)


@transactional
def publish_module(db, mid, user):
    # Admin menerbitkan level langsung (LMS satu admin); peninjauan dua akun tetap tersedia lewat /modules/{id}/review.
    row = require(db.scalar(select(Module).where(Module.id == mid).with_for_update()))
    if row.status == "PUBLISHED":
        raise ServiceError(409, "Level sudah terbit")
    if not db.scalar(select(Lesson.id).where(Lesson.module_id == mid).limit(1)):
        raise ServiceError(422, "Tambahkan minimal satu pelajaran sebelum menerbitkan level")
    row.status = "PUBLISHED"
    row.reviewed_by = user["id"]
    row.review_note = None
    db.flush()
    return record(row)


@transactional
def unpublish_module(db, mid):
    row = require(db.scalar(select(Module).where(Module.id == mid).with_for_update()))
    if row.status != "PUBLISHED":
        raise ServiceError(409, "Level belum terbit")
    row.status = "DRAFT"
    row.reviewed_by = None
    db.flush()
    return record(row)


@transactional
def delete_module(db, mid):
    # Hanya level draf yang belum pernah dipakai siswa: riwayat nilai, progres, dan sertifikat tidak boleh hilang
    row = require(db.scalar(select(Module).where(Module.id == mid).with_for_update()))
    if row.status == "PUBLISHED":
        raise ServiceError(409, "Tarik level ke draf dulu sebelum menghapus")
    lesson_ids = list(db.scalars(select(Lesson.id).where(Lesson.module_id == mid)))
    quiz_ids = list(db.scalars(select(Quiz.id).where(Quiz.module_id == mid)))
    material_ids = list(db.scalars(select(Material.id).where(Material.lesson_id.in_(lesson_ids))))
    used = (db.scalar(select(Attempt.id).where(Attempt.quiz_id.in_(quiz_ids)).limit(1))
            or db.scalar(select(Progress.id).where(Progress.lesson_id.in_(lesson_ids)).limit(1))
            or db.scalar(select(MaterialProgress.id).where(MaterialProgress.material_id.in_(material_ids)).limit(1)))
    if used:
        raise ServiceError(409, "Level ini sudah dikerjakan siswa. Biarkan sebagai draf agar riwayat siswa tetap aman")
    badge_ids = list(db.scalars(select(Badge.id).where(Badge.module_id == mid)))
    for model, cond in ((QuizRun, QuizRun.quiz_id.in_(quiz_ids)), (Question, Question.quiz_id.in_(quiz_ids)),
                        (Quiz, Quiz.id.in_(quiz_ids)), (Material, Material.id.in_(material_ids)),
                        (Lesson, Lesson.id.in_(lesson_ids)), (UserBadge, UserBadge.badge_id.in_(badge_ids)),
                        (Badge, Badge.id.in_(badge_ids))):
        db.execute(model.__table__.delete().where(cond))
    db.delete(row)
    db.flush()


def verify_certificate(db, code):
    cert = db.scalar(select(Certificate).where(Certificate.code == code.strip().upper()))
    # Sertifikat yang belum/tidak disetujui Admin Pusat tidak dianggap sah.
    if not cert or cert.status != "APPROVED":
        raise ServiceError(404, "Sertifikat tidak ditemukan")
    # Hanya data yang memang tercetak di sertifikat
    return {"code": cert.code, "display_name": cert.display_name, "module_title": cert.module_title,
            "score": cert.score, "issued_at": cert.issued_at}
