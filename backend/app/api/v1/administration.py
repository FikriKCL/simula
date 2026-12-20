from io import BytesIO
from typing import Literal
from uuid import uuid4
from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile
from PIL import Image, UnidentifiedImageError
from app.dependencies import admin, get_db
from app.schemas.administration import (CertificateBulkApprove, CertificateDecision, CertificateTemplateSettings,
                                        RegistrationDecision)
from app.services import certificate_service, certificate_template
from app.services import admin_service as service
from app.uploads import upload_root

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(admin)])

@router.get("/overview")
def overview(db=Depends(get_db)):
    return service.overview(db)

@router.get("/members")
def members(q: str = Query("", max_length=200), limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db=Depends(get_db)):
    return service.members(db, q, limit, offset)

@router.get("/registrations")
def registrations(q: str = Query("", max_length=200), status: Literal["PENDING", "APPROVED", "REJECTED"] | None = None,
                  limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db=Depends(get_db)):
    return service.accounts(db, q, status, limit, offset)

@router.patch("/registrations/{uid}")
def decision(uid: int, data: RegistrationDecision, db=Depends(get_db)):
    return service.registration(uid, data, db)

# Sertifikat: hanya Admin Pusat (router /admin) yang boleh menyetujui; pembina tidak.
@router.get("/certificates")
def certificates(status: Literal["PENDING", "APPROVED", "REJECTED"] | None = None,
                 school_id: int | None = Query(None, gt=0), q: str = Query("", max_length=200),
                 limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db=Depends(get_db)):
    return certificate_service.queue(db, status, school_id, q, limit, offset)

@router.post("/certificates/approve")
def approve_certificates(data: CertificateBulkApprove, user=Depends(admin), db=Depends(get_db)):
    return certificate_service.approve_many(db, data.ids, user)

@router.get("/certificate-template")
def certificate_template_info():
    return certificate_template.info()

@router.post("/certificate-template")
async def certificate_template_upload(file: UploadFile = File(...)):
    try:
        raw = await file.read(certificate_template.MAX_BYTES + 1)
    finally:
        await file.close()
    return certificate_template.save_image(raw)

@router.put("/certificate-template/settings")
def certificate_template_settings(data: CertificateTemplateSettings):
    return certificate_template.save_settings(data.model_dump())

@router.delete("/certificate-template")
def certificate_template_delete():
    return certificate_template.remove()

@router.get("/certificate-template/preview")
def certificate_template_preview():
    # Contoh dengan nama panjang supaya Admin Pusat bisa mengecek posisi dan ukuran nama.
    sample = SimpleNamespace(display_name="Siti Aminah Rahmawati Putri", module_title="Contoh Level",
                             quiz_title="Post-test", score=90, code="CONTOH-0000",
                             issued_at=datetime.now(timezone.utc))
    return Response(certificate_service.pdf_bytes(sample), media_type="application/pdf",
                    headers={"Content-Disposition": 'inline; filename="contoh-sertifikat.pdf"', "Cache-Control": "no-store"})

@router.get("/certificates/{cid}/pdf")
def certificate_pdf(cid: int, db=Depends(get_db)):
    # Admin Pusat melihat sertifikat persis seperti yang akan diunduh siswa, sebelum menyetujui.
    certificate, body = certificate_service.review_pdf(db, cid)
    return Response(body, media_type="application/pdf", headers={
        "Content-Disposition": f'inline; filename="{certificate.code}.pdf"', "Cache-Control": "no-store"})

@router.patch("/certificates/{cid}")
def decide_certificate(cid: int, data: CertificateDecision, user=Depends(admin), db=Depends(get_db)):
    return certificate_service.decide(db, cid, data.status, data.note, user)

@router.get("/content")
def content(db=Depends(get_db)):
    return service.content(db)

@router.get("/lessons/{lid}/materials")
def materials(lid: int, limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db=Depends(get_db)):
    return service.materials(db, lid, limit, offset)

@router.post("/uploads/images", status_code=201)
async def upload_image(file: UploadFile = File(...)):
    # Raster files only. Re-encode to strip metadata and reject HTML/SVG masquerading as images.
    try:
        raw = await file.read(10 * 1024 * 1024 + 1)
    finally:
        await file.close()
    if len(raw) > 10 * 1024 * 1024:
        raise HTTPException(413, "Maksimal ukuran gambar 10 MB")
    try:
        with Image.open(BytesIO(raw)) as image:
            if image.format not in ("PNG", "JPEG", "WEBP") or image.width * image.height > 20_000_000:
                raise ValueError()
            image.load()
            name = f"{uuid4().hex}.webp"
            image.convert("RGB").save(upload_root() / name, "WEBP", quality=90)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(422, "Gunakan gambar PNG, JPEG, atau WebP maksimal 20 megapiksel")
    return {"path": f"/uploads/{name}"}


VIDEO_MAX = 200 * 1024 * 1024


@router.post("/uploads/videos", status_code=201)
async def upload_video(file: UploadFile = File(...)):
    # Video lokal: hanya MP4/WebM, dikenali dari isi berkas (bukan nama/tipe kiriman), disimpan per potongan.
    folder = upload_root() / "video"
    folder.mkdir(parents=True, exist_ok=True)
    head = await file.read(16)
    if head[4:8] == b"ftyp":
        ext = "mp4"
    elif head[:4] == b"\x1a\x45\xdf\xa3":
        ext = "webm"
    else:
        await file.close()
        raise HTTPException(422, "Gunakan video MP4 atau WebM")
    target = folder / f"{uuid4().hex}.{ext}"
    size = len(head)
    try:
        with target.open("wb") as out:
            out.write(head)
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > VIDEO_MAX:
                    raise HTTPException(413, "Maksimal ukuran video 200 MB")
                out.write(chunk)
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    finally:
        await file.close()
    return {"path": f"/uploads/video/{target.name}"}


@router.get("/workspace")
def workspace(db=Depends(get_db)):
    return service.workspace(db)


from app.schemas.content import MaterialCreate
from fastapi import Response

@router.put("/materials/{aid}")
def edit_material(aid: int, data: MaterialCreate, withdraw: bool = False, db=Depends(get_db)):
    return service.edit_material(aid, data, withdraw, db)


@router.delete("/materials/{aid}", status_code=204)
def delete_material(aid: int, withdraw: bool = False, force: bool = False, db=Depends(get_db)):
    service.delete_material(aid, withdraw, db, force)
    return Response(status_code=204)


@router.post("/lessons/{lid}/materials", status_code=201)
def create_material(lid: int, data: MaterialCreate, withdraw: bool = False, db=Depends(get_db)):
    return service.create_material(lid, data, withdraw, db)


@router.post("/modules/{mid}/publish")
def publish_module(mid: int, user=Depends(admin), db=Depends(get_db)):
    return service.publish_module(db, mid, user)


@router.post("/modules/{mid}/unpublish")
def unpublish_module(mid: int, db=Depends(get_db)):
    return service.unpublish_module(db, mid)


@router.delete("/modules/{mid}", status_code=204)
def delete_module(mid: int, db=Depends(get_db)):
    service.delete_module(db, mid)
