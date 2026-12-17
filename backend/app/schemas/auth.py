from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field, StringConstraints, model_validator

# Spasi di awal/akhir dibuang sebelum cek panjang: "   " tidak lolos min_length
Trimmed = Annotated[str, StringConstraints(strip_whitespace=True)]


class Register(BaseModel):
    email: EmailStr | None = None
    # Opsional di pendaftaran publik: bila kosong, dibuat otomatis dari email.
    username: str | None = Field(default=None, min_length=3, max_length=40, pattern=r"^[a-z0-9_]+$")
    display_name: Trimmed = Field(min_length=2, max_length=100)
    password: str = Field(min_length=10, max_length=128)
    school_id: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def need_identifier(self):
        if not self.email and not self.username:
            raise ValueError("Isi email atau username")
        return self


class TokenOut(BaseModel):
    access_token: str
    token_type: str
    expires_in: int


class Login(BaseModel):
    email: EmailStr | None = None

    @model_validator(mode="after")
    def identifier(self):
        if not self.email and not self.username:
            raise ValueError("Isi email atau username")
        return self

    username: str | None = Field(default=None, min_length=1, max_length=254)
    password: str = Field(min_length=1, max_length=128)
    # Halaman masuk yang dipakai; None = tanpa pembatasan (klien lama/API).
    portal: Literal["peserta", "admin"] | None = None
