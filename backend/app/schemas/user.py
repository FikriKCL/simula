from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field

from .auth import Register, Trimmed


class StaffCreate(Register):
    # Akun staf dibuat admin dan selalu butuh username eksplisit.
    username: str = Field(min_length=3, max_length=40, pattern=r"^[a-z0-9_]+$")
    role: Literal["STUDENT", "INSTRUCTOR", "REVIEWER", "ADMIN"] = "INSTRUCTOR"


class UserOut(BaseModel):
    email: str | None = None
    avatar_url: str | None = None
    locale: str = "id"
    theme: str = "light"
    id: int
    username: str
    display_name: str
    role: str
    school_id: int | None
    xp: int
    active: bool = True
    registration_status: str = "APPROVED"  # PENDING bila pendaftaran butuh persetujuan admin
    school_ids: list[int] | None = None  # pembina: semua sekolah aktif wewenangnya
    must_change_password: bool = False  # password sementara buatan staf wajib diganti


class UserState(BaseModel):
    active: bool


class SchoolAssign(BaseModel):
    school_id: int = Field(gt=0)


class SchoolsAssign(BaseModel):
    # Kosong = pembina dilepas dari semua sekolah (akses sekolah ditolak sampai ditempatkan lagi).
    school_ids: list[Annotated[int, Field(gt=0)]] = Field(max_length=100)


class StudentCreate(BaseModel):
    """Siswa didaftarkan pembina; password sementara dibuat server dan ditampilkan sekali."""

    display_name: Trimmed = Field(min_length=2, max_length=100)
    username: str | None = Field(default=None, min_length=3, max_length=40, pattern=r"^[a-z0-9_]+$")
    email: EmailStr | None = None
    # Hanya dipakai Admin Pusat; pembina selalu mendaftarkan ke sekolahnya sendiri.
    school_id: int | None = Field(default=None, gt=0)
