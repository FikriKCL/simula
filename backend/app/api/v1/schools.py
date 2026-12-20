from fastapi import APIRouter, Depends, Query

from app import schemas as out
from app.dependencies import admin, get_db
from app.schemas import SchoolCreate, SchoolUpdate
from app.services import school_service as service

router = APIRouter()


@router.get("/schools/public", tags=["Schools"], response_model=list[out.SchoolPublic])
def public_schools(db=Depends(get_db)):
    # Tanpa login: dipakai form daftar siswa untuk memilih sekolah.
    return service.public_schools(db)


@router.get("/schools", tags=["Schools"], response_model=list[out.SchoolOut])
def schools(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(admin),
    db=Depends(get_db),
):
    # Hanya Admin Pusat: daftar lengkap berisi alamat; form daftar memakai /schools/public.
    return service.schools(limit, offset, db)


@router.post(
    "/schools", status_code=201, tags=["Schools"], response_model=out.SchoolOut
)
def school_create(data: SchoolCreate, user=Depends(admin), db=Depends(get_db)):
    return service.school_create(data, user, db)


@router.patch("/schools/{sid}", tags=["Schools"], response_model=out.SchoolOut)
def school_update(sid: int, data: SchoolUpdate, user=Depends(admin), db=Depends(get_db)):
    # Admin Pusat: ubah data sekolah atau kunci/buka akses semua pembinanya (active).
    return service.school_update(sid, data, db)
