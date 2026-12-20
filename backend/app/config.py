import os
from functools import lru_cache
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import dotenv_values
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ENV_FILE = _BACKEND_DIR / ".env"
# Urutan sama dengan pydantic-settings: file belakangan menimpa yang lebih awal
_ENV_FILES = (_ENV_FILE, ".env", "../.env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILES, extra="ignore"
    )
    # Daftar mandiri menunggu persetujuan pembina/Admin Pusat; siapa pun bisa daftar, pengguna anak SD.
    registration_approval_required: bool = True
    upload_dir: str | None = None
    contact_email: str | None = None
    guide_url: str | None = None
    database_url: str
    jwt_secret: str = Field(min_length=32)
    access_token_minutes: int = Field(default=30, ge=1, le=1440)
    cors_origins: list[str] = ["http://localhost:3000"]
    gemini_model: str = "gemini-3.5-flash-lite"
    # Max requests per minute per IP on the public /chat/test playground endpoints
    chat_playground_rate_limit: int = Field(default=20, ge=1, le=1000)

    @field_validator("jwt_secret")
    @classmethod
    def reject_example(cls, value):
        if value.startswith("replace-"):
            raise ValueError(
                "Generate a random JWT_SECRET; do not use the example value"
            )
        return value

    @property
    def psycopg_url(self):
        parts = urlsplit(self.database_url)
        # Prisma's schema parameter is not a libpq connection option.
        query = dict(parse_qsl(parts.query))
        schema = query.pop("schema", "public")
        if schema != "public":
            raise ValueError("This package uses the public schema")
        return urlunsplit(parts._replace(query=urlencode(query)))


@lru_cache
def settings():
    return Settings()


def gemini_api_key() -> str | None:
    """Kunci Gemini, dibaca ulang tiap panggilan (tidak ikut cache settings()).

    Satu sumber untuk klien RAG dan flag `/ui/config`, jadi keduanya selalu sepakat,
    dan kunci yang baru ditambahkan ke .env langsung terpakai tanpa restart server.
    Variabel environment proses menang atas .env, sama seperti Settings.
    """
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    for path in _ENV_FILES:
        value = dotenv_values(path).get("GEMINI_API_KEY")
        if value:
            key = value
    return key or None
