from pydantic import BaseModel, Field

from .auth import Trimmed


class SchoolCreate(BaseModel):
    name: Trimmed = Field(min_length=2, max_length=150)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)


class SchoolUpdate(BaseModel):
    name: Trimmed | None = Field(default=None, min_length=2, max_length=150)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    # False = kunci sekolah: semua pembinanya tidak bisa masuk, sekolah hilang dari form daftar.
    active: bool | None = None


class SchoolOut(SchoolCreate):
    id: int
    active: bool = True


class SchoolPublic(BaseModel):
    """Data sekolah untuk form daftar publik: tanpa alamat."""

    id: int
    name: str
    city: str | None = None
