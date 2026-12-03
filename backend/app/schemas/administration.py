from typing import Literal

from pydantic import BaseModel, Field


class RegistrationDecision(BaseModel):
    status: Literal["PENDING", "APPROVED", "REJECTED"]


class CertificateDecision(BaseModel):
    status: Literal["APPROVED", "REJECTED"]
    note: str | None = Field(default=None, max_length=500)


class CertificateBulkApprove(BaseModel):
    ids: list[int] = Field(min_length=1, max_length=200)
