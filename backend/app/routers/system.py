import socket
from fastapi import APIRouter, Request
from sqlalchemy import text
from ..config import SERVER_IP
from ..database import engine
from ..netinfo import client_info
from ..responses import ok

router = APIRouter(prefix="/api/v1", tags=["system"])


@router.get("/health")
def health():
    db_ok = False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    # IP comes from .env, not gethostbyname() (that gives 127.0.1.1 on Ubuntu)
    return ok({"hostname": socket.gethostname(), "ip": SERVER_IP, "database": db_ok})


@router.get("/whoami")
def whoami(request: Request):
    ip, port, origin = client_info(request)

    return ok({
        "client_ip": ip,
        "client_port": port,
        "server_ip": SERVER_IP,
        "origin": origin.lower(),
        "x_real_ip": request.headers.get("x-real-ip"),
        "x_forwarded_for": request.headers.get("x-forwarded-for")
    })