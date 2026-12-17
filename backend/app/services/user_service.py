import re
import secrets

from sqlalchemy import delete, select

from app.models import InstructorSchool, School, User
from app.security import hasher

from .common import ServiceError, add, record, require, transactional
from .school_service import active_school, instructor_school_ids

# Peran yang selalu terikat ke satu sekolah.
SCHOOL_ROLES = ("STUDENT", "INSTRUCTOR")


def unique_username(db, seed):
    """Username unik dari email/nama, mis. Siti Aminah -> siti_aminah, siti_aminah2, ..."""
    base = re.sub(r"[^a-z0-9_]+", "_", str(seed).split("@")[0].lower()).strip("_")[:30]
    base = base if len(base) >= 3 else f"siswa_{base}".rstrip("_")
    name, n = base, 1
    while db.scalar(select(User.id).where(User.username == name)):
        n += 1
        name = f"{base}{n}"
    return name


@transactional
def create_user(data, role, db, registration_status="APPROVED", must_change_password=False):
    if db.scalar(select(User.id).where(User.username == data.username)):
        raise ServiceError(409, "Username sudah terdaftar")
    if data.email and db.scalar(
        select(User.id).where(User.email == str(data.email).lower())
    ):
        raise ServiceError(409, "Email sudah terdaftar")
    user = add(
        db,
        User(
            username=data.username,
            display_name=data.display_name,
            password_hash=hasher.hash(data.password),
            email=str(data.email).lower() if data.email else None,
            school_id=data.school_id,
            role=role,
            registration_status=registration_status,
            must_change_password=must_change_password,
        ),
    )
    # Always serialize through an allow-list to keep password_hash private.
    return {
        key: value
        for key, value in record(user).items()
        if key not in ("password_hash", "created_at")
    }


def me(user):
    return user


def staff_create(data, user, db):
    # Siswa wajib punya sekolah aktif; pembina boleh dibuat dulu lalu ditempatkan di halaman Pembina/Sekolah.
    # Admin Pusat/reviewer tidak terikat sekolah.
    if data.role in SCHOOL_ROLES and not (data.role == "INSTRUCTOR" and data.school_id is None):
        active_school(db, data.school_id)
    else:
        data.school_id = None
    # Password awal diketahui Admin Pusat, jadi pemilik akun wajib menggantinya.
    return create_user(data, data.role, db, must_change_password=True)


@transactional
def set_school(uid, school_id, user, db):
    account = require(db.get(User, uid))
    if account.role not in SCHOOL_ROLES:
        raise ServiceError(409, "Hanya pembina dan siswa yang terhubung ke sekolah")
    account.school_id = active_school(db, school_id).id
    db.flush()
    return {"id": account.id, "school_id": account.school_id}


@transactional
def set_instructor_schools(uid, school_ids, db):
    """Atur semua sekolah pembina: sekolah pertama jadi sekolah utama, sisanya akses tambahan."""
    account = require(db.get(User, uid))
    if account.role != "INSTRUCTOR":
        raise ServiceError(409, "Hanya pembina yang bisa diberi akses beberapa sekolah")
    ids = list(dict.fromkeys(school_ids))
    for sid in ids:
        if db.get(School, sid) is None:
            raise ServiceError(422, "Sekolah tidak ditemukan")
    if account.school_id not in ids:
        account.school_id = ids[0] if ids else None
    db.execute(delete(InstructorSchool).where(InstructorSchool.user_id == uid))
    for sid in ids:
        if sid != account.school_id:
            db.add(InstructorSchool(user_id=uid, school_id=sid))
    db.flush()
    return {"id": account.id, "school_id": account.school_id, "school_ids": instructor_school_ids(db, account)[0]}


@transactional
def user_state(uid, data, user, db):
    if uid == user["id"]:
        raise ServiceError(409, "Tidak dapat menonaktifkan akun sendiri")
    account = require(db.get(User, uid))
    account.active = data.active
    db.flush()
    return {"id": account.id, "active": account.active}


@transactional
def reset_password(uid, user, db):
    # Tanpa email: admin membuat password sementara dan menyerahkannya langsung ke siswa/pengajar
    if uid == user["id"]:
        raise ServiceError(409, "Tidak dapat mengatur ulang password akun sendiri di sini")
    account = require(db.get(User, uid))
    if account.role == "ADMIN":
        raise ServiceError(403, "Password admin lain tidak dapat diatur ulang dari sini")
    temporary = secrets.token_urlsafe(9)
    account.password_hash = hasher.hash(temporary)
    account.must_change_password = True
    db.flush()
    return {"id": account.id, "temporary_password": temporary}


@transactional
def change_password(data, user, db):
    account = require(db.get(User, user["id"]))
    if not hasher.verify(data.current_password, account.password_hash):
        raise ServiceError(400, "Password lama salah")
    account.password_hash = hasher.hash(data.new_password)
    account.must_change_password = False
    db.flush()
    return {"changed": True}
