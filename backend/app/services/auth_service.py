from sqlalchemy import or_, select

from app.config import settings
from app.models import User
from app.security import DUMMY_HASH, hasher, token_for

from .common import ServiceError
from .school_service import active_school, instructor_school_ids
from .user_service import create_user, unique_username


def username_from_email(db, email):
    """Buat username unik dari email, mis. siti.aminah@x.id -> siti_aminah, siti_aminah2, …"""
    return unique_username(db, email)


def register(data, db):
    # Siswa wajib memilih sekolah asal: data pembina dan laporan dibatasi per sekolah
    active_school(db, data.school_id)
    if not data.username:
        data.username = username_from_email(db, data.email)
    return create_user(data, "STUDENT", db, "PENDING" if settings().registration_approval_required else "APPROVED")


def login(data, db):
    identifier = str(data.email or data.username).lower()
    user = db.scalar(
        select(User).where(or_(User.username == identifier, User.email == identifier))
    )
    valid = hasher.verify(data.password, user.password_hash if user else DUMMY_HASH)
    if not user or not valid:
        raise ServiceError(401, "Username atau password salah")
    # Status akun hanya dijelaskan setelah password benar, supaya tidak membocorkan akun orang lain.
    if user.registration_status == "PENDING":
        raise ServiceError(403, "Pendaftaran masih menunggu persetujuan pembina sekolah atau Admin Pusat.")
    if user.registration_status == "REJECTED":
        raise ServiceError(403, "Pendaftaran ditolak. Hubungi pembina sekolahmu.")
    if not user.active:
        raise ServiceError(403, "Akun sedang dinonaktifkan. Hubungi pembina sekolah atau Admin Pusat.")
    # Sama dengan cek di current_user: token pembina sekolah terkunci tidak berguna, jadi tolak sejak login
    if user.role == "INSTRUCTOR":
        assigned, active = instructor_school_ids(db, user)
        if assigned and not active:
            raise ServiceError(403, "Akses sekolah ini sedang dikunci. Hubungi Admin Pusat.")
    staff = user.role in ("ADMIN", "INSTRUCTOR")
    if data.portal == "admin" and not staff:
        raise ServiceError(403, "Ini halaman masuk Admin Pusat dan pembina. Peserta masuk lewat halaman Masuk peserta.")
    if data.portal == "peserta" and staff:
        raise ServiceError(403, "Akun admin atau pembina masuk lewat halaman Masuk Admin.")
    return token_out(user.id)


def token_out(uid):
    return {
        "access_token": token_for(uid),
        "token_type": "bearer",
        "expires_in": settings().access_token_minutes * 60,
    }
