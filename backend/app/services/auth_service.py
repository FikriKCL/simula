from sqlalchemy import or_, select

from app.config import settings
from app.models import User
from app.security import DUMMY_HASH, hasher, token_for

from .common import ServiceError
from .school_service import active_school
from .user_service import create_user, unique_username


def username_from_email(db, email):
    """Buat username unik dari email, mis. siti.aminah@x.id -> siti_aminah, siti_aminah2, …"""
    return unique_username(db, email)


def register(data, db):
    if data.school_id is not None:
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
    if not user or not valid or not user.active:
        raise ServiceError(401, "Username atau password salah")
    if user.registration_status != "APPROVED":
        raise ServiceError(403, "Pendaftaran belum disetujui atau telah ditolak")
    return token_out(user.id)


def token_out(uid):
    return {
        "access_token": token_for(uid),
        "token_type": "bearer",
        "expires_in": settings().access_token_minutes * 60,
    }
