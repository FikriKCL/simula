from fastapi import APIRouter, Depends

from app import schemas as out
from app.dependencies import admin, current_user, get_db
from app.schemas import StaffCreate, UserState
from app.schemas.user import SchoolAssign, SchoolsAssign
from app.schemas.content import PasswordChange
from app.services import user_service as service

router = APIRouter()


@router.get("/users/me", tags=["Users"], response_model=out.UserOut)
def me(user=Depends(current_user)):
    return service.me(user)


@router.post(
    "/admin/users", status_code=201, tags=["Admin"], response_model=out.UserOut
)
def staff_create(data: StaffCreate, user=Depends(admin), db=Depends(get_db)):
    return service.staff_create(data, user, db)


@router.patch("/admin/users/{uid}/active", tags=["Admin"])
def user_state(uid: int, data: UserState, user=Depends(admin), db=Depends(get_db)):
    return service.user_state(uid, data, user, db)


@router.patch("/admin/users/{uid}/school", tags=["Admin"])
def user_school(uid: int, data: SchoolAssign, user=Depends(admin), db=Depends(get_db)):
    # Admin Pusat memindahkan pembina/siswa ke sekolah lain, atau menghubungkan akun lama.
    return service.set_school(uid, data.school_id, user, db)


@router.put("/admin/users/{uid}/schools", tags=["Admin"])
def instructor_schools(uid: int, data: SchoolsAssign, user=Depends(admin), db=Depends(get_db)):
    # Admin Pusat memberi pembina akses ke beberapa sekolah sekaligus.
    return service.set_instructor_schools(uid, data.school_ids, db)


@router.post("/admin/users/{uid}/password", tags=["Admin"])
def reset_password(uid: int, user=Depends(admin), db=Depends(get_db)):
    return service.reset_password(uid, user, db)


@router.post("/users/me/password", tags=["Users"])
def change_password(data: PasswordChange, user=Depends(current_user), db=Depends(get_db)):
    return service.change_password(data, user, db)
