from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Text, func, true
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class School(Base):
    __tablename__ = "School"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Nonaktif = semua pembina sekolah ini terkunci dan sekolah tidak muncul di form daftar.
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class InstructorSchool(Base):
    """Sekolah tambahan pembina (selain User.school_id), diatur Admin Pusat."""

    __tablename__ = "InstructorSchool"
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("User.id", ondelete="CASCADE"), primary_key=True)
    school_id: Mapped[int] = mapped_column(Integer, ForeignKey("School.id", ondelete="CASCADE"), primary_key=True)
