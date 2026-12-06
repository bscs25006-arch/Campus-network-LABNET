from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import require_admin
from ..models import User
from ..responses import ok

# Every route in this file needs an admin. No cookie = 401, a normal user = 403.
router = APIRouter(prefix="/api/v1/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id).all()
    return ok([{"id": u.id, "email": u.email, "role": u.role, "created_at": u.created_at}
               for u in users])