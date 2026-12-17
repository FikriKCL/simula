from typing import Literal

from pydantic import BaseModel, Field


class RegistrationDecision(BaseModel):
    status: Literal["PENDING", "APPROVED", "REJECTED"]


class CertificateDecision(BaseModel):
    status: Literal["APPROVED", "REJECTED"]
    note: str | None = Field(default=None, max_length=500)


class CertificateBulkApprove(BaseModel):
    ids: list[int] = Field(min_length=1, max_length=200)


class CertificateTemplateSettings(BaseModel):
    name_y: float = Field(ge=5, le=95)  # posisi tengah nama, persen dari atas halaman
    font_size: int = Field(ge=12, le=96)
    color: str = Field(pattern=r"^#[0-9a-fA-F]{6}$")
    show_details: bool = True  # level, nilai, dan tanggal di bawah nama
