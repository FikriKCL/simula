from datetime import datetime

from fastapi import APIRouter, Depends, Query, Response

from app import schemas as out
from app.dependencies import get_db, reviewer, school_scope, staff
from app.services import report_service as service

router = APIRouter()


@router.get(
    "/reports/evaluation", tags=["Reports"], response_model=list[out.EvaluationOut]
)
def evaluation(
    school_id: int | None = Query(None, gt=0),
    user=Depends(reviewer),
    db=Depends(get_db),
):
    # First attempt by quiz kind: repeat practice does not overwrite the baseline.
    return service.evaluation(school_id, user, db)


# Admin Pusat: semua sekolah (atau satu lewat school_id). Pembina: selalu sekolahnya sendiri.
@router.get("/reports/summary", tags=["Reports"])
def summary(school_id: int | None = Query(None, gt=0), user=Depends(staff), db=Depends(get_db)):
    return service.summary(db, school_scope(user), school_id)


@router.get("/reports/export.xlsx", tags=["Reports"])
def export(school_id: int | None = Query(None, gt=0), user=Depends(staff), db=Depends(get_db)):
    content = service.export_xlsx(db, school_scope(user), school_id)
    name = f"laporan-simula-{datetime.now(service.WIB):%Y%m%d}.xlsx"
    return Response(
        content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"},
    )
