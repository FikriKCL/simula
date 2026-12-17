"""Operasi Admin Cabang (pembina): siswa sekolahnya sendiri. Admin Pusat boleh semua sekolah.

`scope` berasal dari dependencies.school_scope: None = Admin Pusat, daftar id = sekolah pembina.
"""

import re
import secrets
from io import BytesIO

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import func, select

from app.models import User
from app.security import hasher

from . import admin_service
from .common import ServiceError, add, require, transactional
from .school_service import active_school
from .user_service import unique_username

# Argon2 sengaja lambat (~0,1 detik per password), jadi satu impor dibatasi.
MAX_IMPORT_ROWS = 200
MAX_IMPORT_BYTES = 1_000_000
_email = TypeAdapter(EmailStr)
_USERNAME = re.compile(r"^[a-z0-9_]{3,40}$")
_HEADERS = {
    "nama": "display_name",
    "nama lengkap": "display_name",
    "nama siswa": "display_name",
    "username": "username",
    "email": "email",
}


def target_school(db, scope, requested):
    """Sekolah tujuan akun baru: pembina dengan satu sekolah otomatis; selain itu wajib memilih."""
    if scope is not None:
        if requested is None and len(scope) == 1:
            requested = scope[0]
        elif requested is None:
            raise ServiceError(422, "Pilih sekolah tujuan dulu")
        elif requested not in scope:
            raise ServiceError(403, "Sekolah ini bukan wewenang Anda")
    return active_school(db, requested).id


def view_school(scope, requested):
    """Filter daftar (daftar id, None = semua). Pembina hanya sekolahnya; boleh mempersempit ke satu."""
    if requested is None:
        return scope
    if scope is not None and requested not in scope:
        raise ServiceError(403, "Sekolah ini bukan wewenang Anda")
    return [requested]


def scoped_student(db, uid, scope, lock=False):
    query = select(User).where(User.id == uid, User.role == "STUDENT")
    if scope is not None:
        query = query.where(User.school_id.in_(scope))
    if lock:
        query = query.with_for_update()
    return require(db.scalar(query), "Siswa tidak ditemukan")


def students(db, scope, q, status, limit, offset):
    return admin_service.accounts(db, q, status, limit, offset, scope)


def members(db, scope, q, limit, offset):
    return admin_service.members(db, q, limit, offset, scope)


def _clean(row):
    name = " ".join(str(row.get("display_name") or "").split())
    username = str(row.get("username") or "").strip().lower() or None
    email = str(row.get("email") or "").strip().lower() or None
    return {"display_name": name, "username": username, "email": email}


def _row_problems(row, taken_usernames, taken_emails):
    problems = []
    if not 2 <= len(row["display_name"]) <= 100:
        problems.append("nama wajib 2-100 karakter")
    if row["username"]:
        if not _USERNAME.match(row["username"]):
            problems.append("username hanya huruf kecil, angka, garis bawah (3-40)")
        elif row["username"] in taken_usernames:
            problems.append("username sudah terdaftar")
    if row["email"]:
        try:
            _email.validate_python(row["email"])
        except ValidationError:
            problems.append("email tidak valid")
        else:
            if row["email"] in taken_emails:
                problems.append("email sudah terdaftar")
    return problems


@transactional
def create_students(db, school_id, rows, first_line=1):
    """Buat semua siswa atau tidak sama sekali; kembalikan password sementara (ditampilkan sekali)."""
    rows = [_clean(r) for r in rows]
    if not rows:
        raise ServiceError(422, "Tidak ada data siswa")
    usernames = {r["username"] for r in rows if r["username"]}
    emails = {r["email"] for r in rows if r["email"]}
    taken_usernames = set(db.scalars(select(User.username).where(User.username.in_(usernames))))
    taken_emails = set(db.scalars(select(User.email).where(func.lower(User.email).in_(emails))))
    errors, seen_u, seen_e = [], set(), set()
    for line, row in enumerate(rows, start=first_line):
        problems = _row_problems(row, taken_usernames | seen_u, taken_emails | seen_e)
        if problems:
            errors.append(f"Baris {line}: {', '.join(problems)}")
        seen_u.add(row["username"])
        seen_e.add(row["email"])
    if errors:
        shown = "; ".join(errors[:5]) + (f"; dan {len(errors) - 5} baris lain" if len(errors) > 5 else "")
        raise ServiceError(422, f"Tidak ada siswa yang disimpan. {shown}")
    created = {}
    # Username yang ditulis dibuat lebih dulu, supaya username otomatis tidak merebutnya.
    for index in sorted(range(len(rows)), key=lambda i: rows[i]["username"] is None):
        row = rows[index]
        temporary = secrets.token_urlsafe(9)
        user = add(
            db,
            User(
                username=row["username"] or unique_username(db, row["email"] or row["display_name"]),
                display_name=row["display_name"],
                email=row["email"],
                password_hash=hasher.hash(temporary),
                role="STUDENT",
                school_id=school_id,
                registration_status="APPROVED",
                must_change_password=True,
            ),
        )
        created[index] = {"id": user.id, "username": user.username, "display_name": user.display_name,
                          "temporary_password": temporary}
    return {"school_id": school_id, "created": [created[i] for i in range(len(rows))]}


def parse_student_sheet(content):
    """Baca sheet pertama .xlsx: baris 1 = judul kolom (Nama wajib, Username/Email opsional)."""
    if len(content) > MAX_IMPORT_BYTES:
        raise ServiceError(413, "Ukuran file maksimal 1 MB")
    from openpyxl import load_workbook  # memakai defusedxml bila terpasang

    try:
        workbook = load_workbook(BytesIO(content), read_only=True, data_only=True)
    except Exception:
        raise ServiceError(422, "File harus berformat Excel (.xlsx)")
    try:
        lines = workbook.worksheets[0].iter_rows(values_only=True)
        header = next(lines, None) or ()
        columns = {i: _HEADERS.get(str(v or "").strip().lower()) for i, v in enumerate(header)}
        if "display_name" not in columns.values():
            raise ServiceError(422, "Baris pertama harus berisi kolom 'Nama'")
        rows = []
        for values in lines:
            row = {key: values[i] for i, key in columns.items() if key and i < len(values)}
            if not any(str(v or "").strip() for v in row.values()):
                continue  # baris kosong
            rows.append(row)
            if len(rows) > MAX_IMPORT_ROWS:
                raise ServiceError(422, f"Maksimal {MAX_IMPORT_ROWS} siswa per impor")
        return rows
    finally:
        workbook.close()


@transactional
def set_student_active(db, uid, active, scope):
    student = scoped_student(db, uid, scope, lock=True)
    student.active = active
    db.flush()
    return {"id": student.id, "active": student.active}


@transactional
def reset_student_password(db, uid, scope):
    student = scoped_student(db, uid, scope, lock=True)
    temporary = secrets.token_urlsafe(9)
    student.password_hash = hasher.hash(temporary)
    student.must_change_password = True
    db.flush()
    return {"id": student.id, "temporary_password": temporary}
