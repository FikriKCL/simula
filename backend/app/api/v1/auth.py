import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm

from app import schemas as out
from app.dependencies import current_user, get_db
from app.schemas import Login, Register
from app.services import auth_service as service

router = APIRouter()

# Batas tebak password: 10 gagal per 15 menit per (IP, username).
# shortcut: hitungan di memori satu proses, ganti ke Redis/DB bila backend dijalankan lebih dari satu worker
_FAIL_LIMIT = 10
_FAIL_WINDOW = 15 * 60
_failures: dict[str, deque[float]] = defaultdict(deque)
_failures_lock = Lock()


def _guarded_login(request: Request, data: Login, db):
    who = (data.username or data.email or "").strip().lower()
    key = f"{request.client.host if request.client else 'unknown'}|{who}"
    now = time.monotonic()
    with _failures_lock:
        hits = _failures[key]
        while hits and now - hits[0] > _FAIL_WINDOW:
            hits.popleft()
        if len(hits) >= _FAIL_LIMIT:
            wait = max(1, int(_FAIL_WINDOW - (now - hits[0])))
            raise HTTPException(429, "Terlalu banyak percobaan masuk. Coba lagi beberapa menit lagi.",
                                headers={"Retry-After": str(wait)})
    try:
        token = service.login(data, db)
    except Exception as error:
        if getattr(error, "status_code", None) == 401:
            with _failures_lock:
                _failures[key].append(time.monotonic())
        raise
    with _failures_lock:
        _failures.pop(key, None)
    return token


@router.post(
    "/auth/register", status_code=201, tags=["Auth"], response_model=out.UserOut
)
def register(data: Register, db=Depends(get_db)):
    return service.register(data, db)


@router.post("/auth/login", tags=["Auth"], response_model=out.TokenOut)
def login(data: Login, request: Request, db=Depends(get_db)):
    return _guarded_login(request, data, db)


@router.post("/auth/token", tags=["Auth"], response_model=out.TokenOut)
def swagger_login(request: Request, data: OAuth2PasswordRequestForm = Depends(), db=Depends(get_db)):
    return _guarded_login(request, Login(username=data.username, password=data.password), db)


@router.post("/auth/refresh", tags=["Auth"], response_model=out.TokenOut)
def refresh(user=Depends(current_user)):
    # Token masih sah -> terbitkan token baru, jadi sesi aktif tidak putus di tengah pekerjaan
    return service.token_out(user["id"])
