import jwt
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.models import School, User
from app.security import bearer


def get_db(request: Request):
    # One transaction per request. Commit occurs before the route returns its response.
    with request.app.state.session_factory() as db:
        try:
            yield db
        except Exception:
            db.rollback()
            raise
        finally:
            db.rollback()  # read-only transactions; services explicitly commit writes


def current_user(token: str = Depends(bearer), db: Session = Depends(get_db)):
    try:
        claims = jwt.decode(
            token,
            settings().jwt_secret,
            algorithms=["HS256"],
            issuer="simula-api",
            audience="simula-web",
            options={"require": ["exp", "iat", "sub"]},
        )
        uid = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            401,
            "Sesi berakhir. Silakan masuk lagi.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.get(User, uid)
    if not user or not user.active or user.registration_status != "APPROVED":
        raise HTTPException(401, "Akun tidak aktif. Hubungi admin SIMULA.")
    # Admin Pusat dapat mengunci semua pembina satu sekolah dengan menonaktifkan sekolahnya.
    if user.role == "INSTRUCTOR" and user.school_id is not None:
        school = db.get(School, user.school_id)
        if school is not None and not school.active:
            raise HTTPException(401, "Akses sekolah ini sedang dikunci. Hubungi Admin Pusat.")
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "role": user.role,
        "school_id": user.school_id,
        "xp": user.xp,
        "active": user.active,
        "email": user.email,
        "avatar_url": user.avatar_url,
        "locale": user.locale,
        "theme": user.theme,
        "created_at": user.created_at,
    }


def roles(*allowed):
    def dependency(user=Depends(current_user)):
        if user["role"] not in allowed:
            raise HTTPException(403, "Tidak memiliki izin")
        return user

    return dependency


# Admin Pusat (PMI/KSR) = ADMIN: semua akses, termasuk konten dan persetujuan sertifikat.
# Admin Cabang (pembina sekolah) = INSTRUCTOR: hanya siswa dan laporan sekolahnya sendiri.
admin = roles("ADMIN")
central_admin = admin
editor = admin  # soal, materi, dan level hanya diubah Admin Pusat
reviewer = roles("ADMIN", "REVIEWER")
staff = roles("ADMIN", "INSTRUCTOR")


def school_scope(user) -> int | None:
    """Sekolah yang boleh diakses akun staf.

    None berarti semua sekolah (Admin Pusat). Pembina selalu dibatasi ke sekolahnya;
    pembina yang belum terhubung ke sekolah ditolak sampai Admin Pusat memilihkannya.
    """
    if user["role"] == "ADMIN":
        return None
    if user["role"] == "INSTRUCTOR":
        if user.get("school_id") is None:
            raise HTTPException(403, "Akun pembina belum terhubung ke sekolah. Hubungi Admin Pusat.")
        return user["school_id"]
    raise HTTPException(403, "Tidak memiliki izin")
