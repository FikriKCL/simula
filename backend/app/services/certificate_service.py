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


def _review(db, certificate, status, note, user):
    if status == APPROVED:
        # Nama di sertifikat mengikuti nama akun saat Admin Pusat menyetujui.
        certificate.display_name = db.get(User, certificate.user_id).display_name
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
    _review(db, certificate, status, (note or "").strip() or None, user)
    db.flush()
    return {c.key: getattr(certificate, c.key) for c in Certificate.__table__.columns}


@transactional
def approve_many(db, ids, user):
    """Setujui sekaligus; hanya yang masih menunggu, sertifikat yang sudah diputuskan tidak diubah."""
    rows = list(db.scalars(
        select(Certificate).where(Certificate.id.in_(ids), Certificate.status == PENDING).with_for_update()
    ))
    for certificate in rows:
        _review(db, certificate, APPROVED, None, user)
    db.flush()
    return {"approved": sorted(c.id for c in rows)}


def pdf_bytes(certificate, approver=None):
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
        # Utuh di tengah tanpa ditarik; template non-A4 mendapat tepi putih (diperingatkan saat unggah).
        c.drawImage(str(template), 0, 0, width, height, preserveAspectRatio=True, anchor="c")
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
    # Desain bawaan (dipakai bila Admin Pusat belum mengunggah template sendiri).
    navy, red, gold, ink, soft = (HexColor(v) for v in ("#15334a", "#ee3537", "#c9a227", "#1f2937", "#6b7280"))
    c.setFillColor(HexColor("#fffdf7"))
    c.rect(0, 0, width, height, fill=1, stroke=0)
    c.setStrokeColor(navy)
    c.setLineWidth(10)
    c.rect(18, 18, width - 36, height - 36, stroke=1, fill=0)
    c.setStrokeColor(gold)
    c.setLineWidth(1.5)
    c.rect(34, 34, width - 68, height - 68, stroke=1, fill=0)
    c.setStrokeColor(red)
    c.setLineWidth(0.8)
    c.rect(40, 40, width - 80, height - 80, stroke=1, fill=0)
    for x, y in ((40, 40), (width - 40, 40), (40, height - 40), (width - 40, height - 40)):
        c.saveState()
        c.translate(x, y)
        c.rotate(45)
        c.setFillColor(red)
        c.rect(-7, -7, 14, 14, fill=1, stroke=0)
        c.setFillColor(gold)
        c.rect(-3, -3, 6, 6, fill=1, stroke=0)
        c.restoreState()

    # Logo SIMULA: tanda plus merah membulat + tulisan
    lx, ly = width / 2 - 52, height - 92
    c.setFillColor(red)
    c.roundRect(lx + 7, ly, 10, 24, 3, fill=1, stroke=0)
    c.roundRect(lx, ly + 7, 24, 10, 3, fill=1, stroke=0)
    c.setFont("SimulaBold", 22)
    c.drawString(lx + 32, ly + 4, "simula")

    def centred(text, y, font, size, color, spacing=0):
        c.setFillColor(color)
        c.setFont(font, size)
        if spacing:
            c.saveState()  # jarak huruf (Tc) tidak boleh terbawa ke teks berikutnya
            t = c.beginText()
            t.setFont(font, size)
            t.setCharSpace(spacing)
            w = c.stringWidth(text, font, size) + spacing * (len(text) - 1)
            t.setTextOrigin((width - w) / 2, y)
            t.textOut(text)
            c.drawText(t)
            c.restoreState()
        else:
            c.drawCentredString(width / 2, y, text)

    centred("SERTIFIKAT", height - 150, "Times-Bold", 46, navy, 8)
    centred("PENYELESAIAN PEMBELAJARAN PMR", height - 176, "SimulaBold", 12, red, 3)
    c.setStrokeColor(gold)
    c.setLineWidth(1)
    c.line(width / 2 - 120, height - 190, width / 2 + 120, height - 190)
    centred("Diberikan kepada", height - 222, "Times-Italic", 15, soft)

    name, size = certificate.display_name, 34
    while size > 14 and c.stringWidth(name, "SimulaBold", size) > width - 200:
        size -= 2  # nama panjang diperkecil agar tetap di dalam bingkai
    centred(name, height - 268, "SimulaBold", size, navy)
    line_w = max(260, c.stringWidth(name, "SimulaBold", size) + 40)
    c.setStrokeColor(red)
    c.setLineWidth(1.2)
    c.line((width - line_w) / 2, height - 280, (width + line_w) / 2, height - 280)

    def paragraph(value, size, bold=False, color="#1f2937"):
        style = ParagraphStyle("center", fontName="SimulaBold" if bold else "SimulaRegular", fontSize=size,
                               leading=size * 1.35, textColor=HexColor(color), alignment=1)
        return Paragraph(escape(str(value)), style)

    story = [
        paragraph("telah menyelesaikan seluruh materi dan lulus tes akhir", 13),
        Spacer(1, 6),
        paragraph(certificate.module_title, 17, True, "#15334a"),
        Spacer(1, 6),
        paragraph(f"dengan nilai {certificate.score}/100", 13),
    ]
    content = KeepInFrame(width - 220, 90, story, mode="shrink")
    content.wrapOn(c, width - 220, 90)
    content.drawOn(c, 110, height - 385)

    # Kaki: tanggal (kiri), lencana nilai (tengah), persetujuan Admin Pusat (kanan)
    approved_at = getattr(certificate, "reviewed_at", None) or certificate.issued_at
    base = 118
    c.setFillColor(soft)
    c.setFont("SimulaRegular", 10)
    c.drawCentredString(190, base + 22, "Tanggal terbit")
    c.setFillColor(ink)
    c.setFont("SimulaBold", 12)
    c.drawCentredString(190, base + 4, approved_at.strftime("%d-%m-%Y"))
    c.setStrokeColor(navy)
    c.setLineWidth(0.8)
    c.line(110, base - 4, 270, base - 4)

    c.setFillColor(gold)
    c.circle(width / 2, base + 12, 34, fill=1, stroke=0)
    c.setFillColor(HexColor("#fffdf7"))
    c.circle(width / 2, base + 12, 28, fill=1, stroke=0)
    c.setFillColor(red)
    c.setFont("SimulaBold", 18)
    c.drawCentredString(width / 2, base + 10, str(certificate.score))
    c.setFillColor(soft)
    c.setFont("SimulaRegular", 7)
    c.drawCentredString(width / 2, base, "NILAI")

    signer = approver or "Admin Pusat SIMULA"
    c.setFillColor(soft)
    c.setFont("SimulaRegular", 10)
    c.drawCentredString(width - 190, base + 22, "Disetujui oleh")
    c.setFillColor(ink)
    c.setFont("SimulaBold", 12)
    while c.stringWidth(signer, "SimulaBold", 12) > 170 and len(signer) > 4:
        signer = signer[:-2] + "…"
    c.drawCentredString(width - 190, base + 4, signer)
    c.line(width - 270, base - 4, width - 110, base - 4)
    c.setFillColor(soft)
    c.setFont("SimulaRegular", 9)
    c.drawCentredString(width - 190, base - 16, "Admin Pusat SIMULA")

    c.setFillColor(navy)
    c.setFont("SimulaRegular", 8)
    c.drawCentredString(width / 2, 62, f"Kode: {certificate.code} (cek keaslian di halaman /sertifikat SIMULA)")
    c.setFillColor(soft)
    c.drawCentredString(width / 2, 50, "Dokumen penyelesaian pembelajaran SIMULA; bukan sertifikasi kompetensi profesi.")
    c.showPage()
    c.save()
    return out.getvalue()


def approver_name(db, certificate):
    """Nama Admin Pusat yang menyetujui, untuk ditulis di sertifikat."""
    reviewer = db.get(User, certificate.reviewed_by) if certificate.reviewed_by else None
    return reviewer.display_name if reviewer else None


def review_pdf(db, cid):
    """PDF sertifikat siswa untuk diperiksa Admin Pusat (status apa pun)."""
    certificate = require(db.get(Certificate, cid), "Sertifikat tidak ditemukan")
    return certificate, pdf_bytes(certificate, approver_name(db, certificate))
