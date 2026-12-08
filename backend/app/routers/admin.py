from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import require_admin
from ..models import User, AccessLog
from ..responses import ok
from ..models import AccessLog

# Every route in this file needs an admin. No cookie = 401, a normal user = 403.
router = APIRouter(prefix="/api/v1/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id).all()
    return ok([{"id": u.id, "email": u.email, "role": u.role, "created_at": u.created_at}
               for u in users])

@router.get("/logs")
def get_logs(db: Session = Depends(get_db)):
    logs = db.query(AccessLog).order_by(AccessLog.timestamp.desc()).limit(100).all()

    return ok([
        {
            "id": log.id,
            "client_ip": log.client_ip,
            "client_port": log.client_port,
            "origin": log.origin,
            "method": log.method,
            "endpoint": log.endpoint,
            "status_code": log.status_code,
            "response_ms": log.response_ms,
            "timestamp": log.timestamp
        }
        for log in logs
    ])
@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(AccessLog).count()
    local = db.query(AccessLog).filter(AccessLog.origin == "LOCAL").count()
    remote = db.query(AccessLog).filter(AccessLog.origin == "REMOTE").count()

    return ok({
        "total_requests": total,
        "local_requests": local,
        "remote_requests": remote
    })