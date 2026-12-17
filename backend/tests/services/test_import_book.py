import pymupdf
from sqlalchemy import select

from app.config import settings
from app.database import create_database
from app.import_modules import import_book
from app.models import Lesson, Material, Module, User


def test_import_book_adds_optional_pdf_once(client, tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    settings.cache_clear()
    pdf = tmp_path / "buku.pdf"
    doc = pymupdf.open()
    for text in ("Kebersihan diri", "Gizi seimbang"):
        doc.new_page().insert_text((72, 72), text)
    doc.save(pdf)

    engine, factory = create_database()
    try:
        with factory.begin() as db:
            owner = db.scalar(select(User.id).where(User.role == "ADMIN"))
            module = Module(topic_id=3, level=3, title="KR 3", description="", status="PUBLISHED", created_by=owner)
            db.add(module)
            db.flush()
            db.add(Lesson(module_id=module.id, position=1, title="Bagian 3", body=""))
            db.flush()
            first = import_book(db, pdf, "KR", 3, "Remaja Sehat", "")
            again = import_book(db, pdf, "KR", 3, "Remaja Sehat", "")  # idempoten: perbarui, bukan tambah
            rows = db.scalars(select(Material).where(Material.title == "Buku Bacaan Remaja Sehat")).all()
            assert first.id == again.id and len(rows) == 1
            row = rows[0]
            assert row.kind == "PDF" and row.required is False and row.page_count == 2 and row.position == 50
            assert "Gizi seimbang" in row.body
            assert row.url == "/uploads/modul/buku/remaja-sehat/dokumen.pdf"
            assert (tmp_path / "uploads/modul/buku/remaja-sehat/002.jpg").exists()
    finally:
        engine.dispose()
        settings.cache_clear()  # lepas UPLOAD_DIR sementara dari cache untuk tes berikutnya
