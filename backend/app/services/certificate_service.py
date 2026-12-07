from datetime import datetime, timezone
from io import BytesIO
from uuid import uuid4
from xml.sax.saxutils import escape

from sqlalchemy import func, or_, select

from app.models import Certificate, Module, School, User

from . import certificate_template
from .common import ServiceError, add, records, require, transactional

# Sertifikat baru menunggu persetujuan Admin Pusat sebelum bisa diunduh atau diverifikasi.
PENDING, APPROVED, REJECTED = "PENDING", "APPROVED", "REJECTED"


def issue(db, attempt, quiz, learner):
    existing = db.scalar(
        select(Certificate).where(
            Certificate.user_id == learner.id, Certificate.quiz_id == quiz.id
        ).with_for_update()
    )
    if existing:
        if existing.status == REJECTED:
            # Lulus lagi setelah ditolak: masuk antrean lagi dengan nilai terbaru.
            existing.attempt_id = attempt.id
            existing.score = attempt.score
            existing.display_name = learner.display_name
            existing.status = PENDING
            existing.reviewed_by = existing.reviewed_at = existing.note = None
            db.flush()
        return existing
    module = require(db.get(Module, quiz.module_id))
    return add(
        db,
        Certificate(
            user_id=learner.id,
            quiz_id=quiz.id,
            attempt_id=attempt.id,
            code="SIMULA-" + uuid4().hex.upper(),
            display_name=learner.display_name,
            module_title=module.title,
            quiz_title=quiz.title,
            score=attempt.score,
            status=PENDING,
        ),
    )


def certificates(user, db):
    return records(
        db.scalars(
            select(Certificate)
            .where(Certificate.user_id == user["id"])
            .order_by(Certificate.issued_at.desc())
        )
    )


def owned(cid, user, db):
    return require(
        db.scalar(
            select(Certificate).where(
                Certificate.id == cid, Certificate.user_id == user["id"]
            )
        ),
        "Sertifikat tidak ditemukan",
    )


def downloadable(cid, user, db):
    certificate = owned(cid, user, db)
    if certificate.status == PENDING:
        raise ServiceError(409, "Sertifikat masih menunggu persetujuan Admin Pusat")
    if certificate.status == REJECTED:
        reason = f" Catatan: {certificate.note}" if certificate.note else ""
        raise ServiceError(409, "Sertifikat tidak disetujui." + reason)
    return certificate


def queue(db, status, school_id, q, limit, offset):
    """Daftar sertifikat untuk Admin Pusat, dengan nama siswa dan sekolahnya."""
    query = (
        select(Certificate, User.username, User.school_id, School.name)
        .join(User, User.id == Certificate.user_id)
        .outerjoin(School, School.id == User.school_id)
    )
    if status:
        query = query.where(Certificate.status == status)
    if school_id is not None:
        query = query.where(User.school_id == school_id)
    if q:
        query = query.where(or_(Certificate.display_name.icontains(q, autoescape=True),
                                User.username.icontains(q, autoescape=True),
                                Certificate.code.icontains(q, autoescape=True)))
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.execute(query.order_by(Certificate.issued_at.desc(), Certificate.id.desc()).limit(limit).offset(offset))
    items = []
    for certificate, username, sid, school in rows:
        item = {c.key: getattr(certificate, c.key) for c in Certificate.__table__.columns}
        items.append(dict(item, username=username, school_id=sid, school_name=school))
    return {"items": items, "total": total, "limit": limit, "offset": offset}


def _review(certificate, status, note, user):
    certificate.status = status
    certificate.note = note
    certificate.reviewed_by = user["id"]
    certificate.reviewed_at = datetime.now(timezone.utc)


@transactional
def decide(db, cid, status, note, user):
    certificate = require(
        db.scalar(select(Certificate).where(Certificate.id == cid).with_for_update()),
        "Sertifikat tidak ditemukan",
    )
    if status == REJECTED and not (note or "").strip():
        raise ServiceError(422, "Tulis alasan penolakan agar siswa tahu yang perlu diperbaiki")
    _review(certificate, status, (note or "").strip() or None, user)
    db.flush()
    return {c.key: getattr(certificate, c.key) for c in Certificate.__table__.columns}


@transactional
def approve_many(db, ids, user):
    """Setujui sekaligus; hanya yang masih menunggu, sertifikat yang sudah diputuskan tidak diubah."""
    rows = list(db.scalars(
        select(Certificate).where(Certificate.id.in_(ids), Certificate.status == PENDING).with_for_update()
    ))
    for certificate in rows:
        _review(certificate, APPROVED, None, user)
    db.flush()
    return {"approved": sorted(c.id for c in rows)}


def pdf_bytes(certificate):
    from pathlib import Path

    import reportlab
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    from reportlab.platypus import KeepInFrame, Paragraph, Spacer

    fontdir = Path(reportlab.__file__).parent / "fonts"
    if "SimulaRegular" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("SimulaRegular", str(fontdir / "Vera.ttf")))
        pdfmetrics.registerFont(TTFont("SimulaBold", str(fontdir / "VeraBd.ttf")))
    out = BytesIO()
    width, height = landscape(A4)
    c = canvas.Canvas(out, pagesize=(width, height))
    c.setTitle("Sertifikat Pembelajaran SIMULA")
    c.setAuthor("SIMULA")
    template = certificate_template.image_path()
    if template is not None:
        # Template unggahan Admin Pusat: nama akun terdaftar ditulis di posisi yang diatur.
        look = certificate_template.settings()
        c.drawImage(str(template), 0, 0, width, height)
        size = look["font_size"]
        name_y = height * (1 - look["name_y"] / 100)
        c.setFillColor(HexColor(look["color"]))
        c.setFont("SimulaBold", size)
        name = certificate.display_name
        while size > 12 and c.stringWidth(name, "SimulaBold", size) > width * 0.8:
            size -= 2  # nama panjang diperkecil agar tetap di dalam halaman
        c.setFont("SimulaBold", size)
        c.drawCentredString(width / 2, name_y - size * 0.35, name)
        if look["show_details"]:
            c.setFont("SimulaRegular", 13)
            detail = f"{certificate.module_title} · Nilai {certificate.score}/100 · {certificate.issued_at:%d-%m-%Y}"
            c.drawCentredString(width / 2, name_y - size * 0.35 - 30, detail)
        code_text = f"Kode: {certificate.code} (cek keaslian di halaman /sertifikat SIMULA)"
        code_width = c.stringWidth(code_text, "SimulaRegular", 8)
        c.setFillColor(HexColor("#ffffff"))  # latar putih agar kode terbaca di atas desain apa pun
        c.rect((width - code_width) / 2 - 6, 8, code_width + 12, 15, fill=1, stroke=0)
        c.setFillColor(HexColor("#15334a"))
        c.setFont("SimulaRegular", 8)
        c.drawCentredString(width / 2, 12, code_text)
        c.showPage()
        c.save()
        return out.getvalue()
    c.setFillColor(HexColor("#f5faff"))
    c.rect(0, 0, width, height, fill=1, stroke=0)
    c.setStrokeColor(HexColor("#369df5"))
    c.setLineWidth(3)
    c.roundRect(24, 24, width - 48, height - 48, 12, stroke=1, fill=0)

    def paragraph(value, size=16, bold=False, color="#15334a"):
        style = ParagraphStyle(
            "center",
            fontName="SimulaBold" if bold else "SimulaRegular",
            fontSize=size,
            leading=size * 1.3,
            textColor=HexColor(color),
            alignment=1,
        )
        return Paragraph(escape(str(value)), style)

    def fixed(value, y, size, bold=False, color="#15334a"):
        p = paragraph(value, size, bold, color)
        w, h = p.wrap(width - 120, 90)
        p.drawOn(c, 60, y - h)

    fixed("SIMULA", height - 55, 24, True, "#ee3537")
    fixed("SERTIFIKAT PEMBELAJARAN", height - 105, 30, True)
    story = [
        paragraph("Diberikan kepada", 14),
        Spacer(1, 12),
        paragraph(certificate.display_name, 24, True),
        Spacer(1, 18),
        paragraph("Telah menyelesaikan dan lulus post-test", 14),
        Spacer(1, 12),
        paragraph(certificate.module_title, 20, True),
        Spacer(1, 8),
        paragraph(certificate.quiz_title, 14),
        Spacer(1, 16),
        paragraph(f"Nilai: {certificate.score}/100", 16, True),
        Spacer(1, 12),
        paragraph("Diterbitkan: " + certificate.issued_at.strftime("%d-%m-%Y"), 12),
    ]
    content = KeepInFrame(width - 120, height - 285, story, mode="shrink")
    content.wrapOn(c, width - 120, height - 285)
    content.drawOn(c, 60, 110)
    fixed(f"Kode: {certificate.code} (cek keaslian di halaman /sertifikat SIMULA)", 85, 9)
    fixed(
        "Dokumen penyelesaian pembelajaran SIMULA; bukan sertifikasi kompetensi profesi.",
        62,
        9,
    )
    c.showPage()
    c.save()
    return out.getvalue()
