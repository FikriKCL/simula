"""Admin Cabang (pembina sekolah): kelola siswa sekolahnya sendiri.

Admin Pusat juga boleh memakai rute ini untuk semua sekolah (school_scope = None).
"""

from typing import Literal

from fastapi import APIRouter, Depends, File, Query, UploadFile

from app.dependencies import get_db, school_scope, staff
from app.schemas import UserState
from app.schemas.administration import RegistrationDecision
from app.schemas.user import StudentCreate
from app.services import admin_service, school_service
from app.services import school_admin_service as service
from app.services.common import ServiceError

router = APIRouter(prefix="/school", tags=["Sekolah"])


@router.get("/schools")
def my_schools(user=Depends(staff), db=Depends(get_db)):
    """Sekolah yang boleh dikelola akun ini (untuk pilihan sekolah pembina)."""
    return school_service.staff_schools(db, school_scope(user))


@router.get("/students")
def students(
    q: str = Query("", max_length=200),
    status: Literal["PENDING", "APPROVED", "REJECTED"] | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    school_id: int | None = Query(None, gt=0),
    user=Depends(staff),
    db=Depends(get_db),
):
    return service.students(db, service.view_school(school_scope(user), school_id), q, status, limit, offset)


@router.get("/members")
def members(
    q: str = Query("", max_length=200),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    school_id: int | None = Query(None, gt=0),
    user=Depends(staff),
    db=Depends(get_db),
):
    return service.members(db, service.view_school(school_scope(user), school_id), q, limit, offset)


@router.post("/students", status_code=201)
def create_student(data: StudentCreate, user=Depends(staff), db=Depends(get_db)):
    school_id = service.target_school(db, school_scope(user), data.school_id)
    return service.create_students(db, school_id, [data.model_dump()])["created"][0]


@router.post("/students/import", status_code=201)
async def import_students(
    file: UploadFile = File(...),
    school_id: int | None = Query(None, gt=0),
    user=Depends(staff),
    db=Depends(get_db),
):
    target = service.target_school(db, school_scope(user), school_id)
    content = await file.read(service.MAX_IMPORT_BYTES + 1)
    if not content:
        raise ServiceError(422, "File kosong")
    rows = service.parse_student_sheet(content)
    # Baris 1 adalah judul kolom, jadi data mulai di baris 2 (untuk pesan error).
    return service.create_students(db, target, rows, first_line=2)


@router.patch("/students/{uid}/registration")
def registration(uid: int, data: RegistrationDecision, user=Depends(staff), db=Depends(get_db)):
    scope = school_scope(user)
    service.scoped_student(db, uid, scope)
    return admin_service.registration(uid, data, db, scope)


@router.patch("/students/{uid}/active")
def student_active(uid: int, data: UserState, user=Depends(staff), db=Depends(get_db)):
    return service.set_student_active(db, uid, data.active, school_scope(user))


@router.post("/students/{uid}/password")
def student_password(uid: int, user=Depends(staff), db=Depends(get_db)):
    return service.reset_student_password(db, uid, school_scope(user))
