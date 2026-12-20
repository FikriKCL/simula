"""Template sertifikat unggahan Admin Pusat: gambar latar + posisi nama siswa.

Disimpan sebagai berkas (bukan tabel) di <upload_dir>/sertifikat: template.png dan settings.json.
"""

import json
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from app.uploads import upload_root

from .common import ServiceError

DEFAULTS = {"name_y": 45.0, "font_size": 36, "color": "#15334a", "show_details": True}
MAX_BYTES = 10 * 1024 * 1024


def _dir():
    folder = upload_root() / "sertifikat"
    folder.mkdir(exist_ok=True)
    return folder


def image_path():
    path = _dir() / "template.png"
    return path if path.exists() else None


def settings():
    try:
        saved = json.loads((_dir() / "settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    return {**DEFAULTS, **{k: v for k, v in saved.items() if k in DEFAULTS}}


def _ratio_warning(path):
    with Image.open(path) as image:
        ratio = image.width / image.height
    if abs(ratio / 2 ** 0.5 - 1) <= 0.03:  # toleransi 3% dari rasio A4 (1,414:1)
        return None
    return (f"Ukuran template {ratio:.2f}:1, bukan A4 mendatar (1,41:1). Template dipasang utuh tanpa ditarik, "
            "jadi ada tepi putih di sertifikat. Disarankan A4 mendatar, mis. 3508×2480 piksel.")


def info():
    path = image_path()
    return {"template": path is not None,
            "image_url": f"/uploads/sertifikat/template.png?v={int(path.stat().st_mtime)}" if path else None,
            "warning": _ratio_warning(path) if path else None,
            "settings": settings()}


def _pdf_to_png(raw):
    """Halaman pertama PDF dirender jadi PNG (lebar ~3508 px, setara A4 300 dpi)."""
    import pymupdf

    try:
        with pymupdf.open(stream=raw, filetype="pdf") as doc:
            if doc.page_count < 1 or doc.needs_pass:
                raise ValueError()
            page = doc[0]
            zoom = min(3508 / max(page.rect.width, page.rect.height), 6)
            return page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False).tobytes("png")
    except (RuntimeError, ValueError):
        raise ServiceError(422, "PDF tidak bisa dibaca. Pastikan tidak dikunci kata sandi")


def save_image(raw):
    if len(raw) > MAX_BYTES:
        raise ServiceError(413, "Maksimal ukuran template 10 MB")
    if raw.startswith(b"%PDF"):
        raw = _pdf_to_png(raw)
    elif raw.startswith(b"PK"):
        # shortcut: Word/DOCX tidak dirender di server (butuh LibreOffice); minta diekspor ke PDF dulu.
        raise ServiceError(422, "File Word belum didukung. Di Word pilih File > Simpan Sebagai > PDF, lalu unggah PDF-nya")
    try:
        with Image.open(BytesIO(raw)) as image:
            if image.format not in ("PNG", "JPEG", "WEBP") or image.width * image.height > 40_000_000:
                raise ValueError()
            if image.width < image.height:
                raise ServiceError(422, "Template harus mendatar (landscape), mis. A4 3508×2480 piksel")
            image.load()
            # Simpan ulang sebagai PNG: buang metadata dan tolak berkas yang menyamar sebagai gambar.
            image.convert("RGB").save(_dir() / "template.png", "PNG")
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise ServiceError(422, "Gunakan PDF atau gambar PNG, JPEG, WebP maksimal 40 megapiksel")
    return info()


def save_settings(data):
    (_dir() / "settings.json").write_text(json.dumps(data), encoding="utf-8")
    return info()


def remove():
    for name in ("template.png", "settings.json"):
        (_dir() / name).unlink(missing_ok=True)
    return info()
