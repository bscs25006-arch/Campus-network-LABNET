"""
Student side: see labs and live PC status, book and cancel a PC  (Aisha, task B5)
Every route here needs a login (get_current_user gives 401 without one).
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Booking, Lab, Pc, User
from ..responses import ok
from ..schemas import BookingIn
from ..services import active_booking_pc_ids, lab_to_dict, pc_status, pc_to_dict, utcnow

router = APIRouter(prefix="/api/v1", tags=["labs and bookings (students)"])

ALLOWED_DURATIONS = (15, 30, 60)   # minutes a booking can hold a PC


@router.get("/labs")
def list_labs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """All labs, with how many PCs are free / busy / reserved / offline in each."""
    booked = active_booking_pc_ids(db)
    result = []

    for lab in db.query(Lab).order_by(Lab.id).all():
        counts = {"free": 0, "busy": 0, "reserved": 0, "offline": 0}
        for pc in db.query(Pc).filter(Pc.lab_id == lab.id).all():
            status = pc_status(pc, booked)
            counts[status] = counts[status] + 1

        lab_data = lab_to_dict(lab)
        lab_data["pcs"] = counts
        result.append(lab_data)

    return ok(result)


@router.get("/labs/{lab_id}/pcs")
def lab_pcs(lab_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Every PC in one lab with its live status."""
    lab = db.get(Lab, lab_id)
    if lab is None:
        raise HTTPException(status_code=404, detail="Lab not found")

    booked = active_booking_pc_ids(db)
    pcs = []
    for pc in db.query(Pc).filter(Pc.lab_id == lab.id).order_by(Pc.hostname).all():
        pcs.append(pc_to_dict(pc, pc_status(pc, booked), lab.name))

    return ok({"lab": lab_to_dict(lab), "pcs": pcs})


@router.post("/bookings")
def create_booking(body: BookingIn, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    """Reserve a free PC for 15, 30 or 60 minutes, with a short purpose."""
    pc = db.get(Pc, body.pc_id)
    if pc is None:
        raise HTTPException(status_code=404, detail="PC not found")

    if body.duration_min not in ALLOWED_DURATIONS:
        raise HTTPException(status_code=400, detail="Duration must be 15, 30 or 60 minutes")

    purpose = body.purpose.strip()
    if len(purpose) < 3:
        raise HTTPException(status_code=400, detail="Please write a purpose of at least 3 characters")

    now = utcnow()

    # one active booking per student
    my_active = db.query(Booking).filter(Booking.user_id == user.id,
                                         Booking.state == "active",
                                         Booking.ends_at > now).first()
    if my_active:
        raise HTTPException(status_code=400, detail="You already hold an active booking")

    # only a free PC can be booked
    status = pc_status(pc, active_booking_pc_ids(db))
    if status != "free":
        raise HTTPException(status_code=400, detail=f"PC is {status}, only free PCs can be booked")

    booking = Booking(user_id=user.id, pc_id=pc.id, starts_at=now,
                      ends_at=now + timedelta(minutes=body.duration_min), state="active",
                      duration_min=body.duration_min, purpose=purpose)
    db.add(booking)
    db.commit()
    db.refresh(booking)

    return ok({
        "id": booking.id,
        "pc_id": pc.id,
        "hostname": pc.hostname,
        "starts_at": booking.starts_at,
        "ends_at": booking.ends_at,
        "duration_min": booking.duration_min,
        "purpose": booking.purpose,
        "state": booking.state,
    }, 201)


@router.get("/bookings")
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """The logged-in student's own bookings, newest first."""
    bookings = db.query(Booking).filter(Booking.user_id == user.id).order_by(Booking.id.desc()).all()

    result = []
    for booking in bookings:
        pc = db.get(Pc, booking.pc_id)
        result.append({
            "id": booking.id,
            "pc_id": booking.pc_id,
            "hostname": pc.hostname if pc else None,
            "lab_id": pc.lab_id if pc else None,
            "starts_at": booking.starts_at,
            "ends_at": booking.ends_at,
            "duration_min": booking.duration_min,
            "purpose": booking.purpose,
            "state": booking.state,
        })
    return ok(result)


@router.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: int, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    """Cancel your own active booking. Someone else's booking looks like 404 to you."""
    booking = db.get(Booking, booking_id)
    if booking is None or booking.user_id != user.id:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.state != "active":
        raise HTTPException(status_code=400, detail=f"Booking is already {booking.state}")

    booking.state = "cancelled"
    db.commit()
    return ok({"message": "Booking cancelled"})
