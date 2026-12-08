"""
Heartbeat route: the PC agent checks in here every 30 seconds  (Aisha, task B3)
"""
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..logic import place_ip
from ..models import Booking, Heartbeat, Lab, Pc
from ..netinfo import client_info
from ..responses import ok
from ..schemas import HeartbeatIn
from ..security import hash_key
from ..services import active_booking_pc_ids, pc_status, utcnow

router = APIRouter(prefix="/api/v1", tags=["pc agent"])


@router.post("/heartbeat")
def heartbeat(body: HeartbeatIn, request: Request,
              x_pc_key: str | None = Header(default=None),
              db: Session = Depends(get_db)):
    # 1. check the PC key (sent in the X-PC-Key header). Wrong or missing = 401.
    if not x_pc_key:
        raise HTTPException(status_code=401, detail="Missing PC key")

    pc = db.query(Pc).filter(Pc.key_hash == hash_key(x_pc_key)).first()
    if pc is None:
        raise HTTPException(status_code=401, detail="Invalid PC key")

    # 2. find the PC's IP from the TCP connection. We never trust an IP sent in the body.
    ip, port, origin = client_info(request)

    # 3. find which lab subnet holds this IP (a PC moved to another lab shows up there)
    labs = []
    for lab in db.query(Lab).all():
        labs.append((lab.id, lab.subnet))
    pc.lab_id = place_ip(ip, labs)

    # 4. save the latest state on the PC and keep a history row
    now = utcnow()
    pc.last_ip = ip
    pc.origin = origin
    pc.last_seen = now
    pc.user_logged_in = body.user_logged_in
    pc.idle_s = body.idle_s

    db.add(Heartbeat(pc_id=pc.id, received_at=now, ip=ip,
                     user_logged_in=body.user_logged_in, idle_s=body.idle_s))

    # 5. if someone logs in on a reserved PC, the booking has been "used"
    if body.user_logged_in:
        booking = db.query(Booking).filter(Booking.pc_id == pc.id,
                                           Booking.state == "active",
                                           Booking.ends_at > now).first()
        if booking:
            booking.state = "used"

    db.commit()

    # 6. tell the agent what the server thinks
    lab_name = None
    if pc.lab_id:
        lab_name = db.get(Lab, pc.lab_id).name

    return ok({
        "status": pc_status(pc, active_booking_pc_ids(db)),
        "lab": lab_name,
        "placed": lab_name is not None,
        "ip_seen": ip,
    })
