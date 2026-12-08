"""
Helpers shared by the lab, heartbeat and admin routes  (Aisha, task B4)
"""
from datetime import datetime, timedelta, timezone

from .config import OFFLINE_AFTER_S, BUSY_IDLE_MIN, HEARTBEAT_KEEP_DAYS
from .database import SessionLocal
from .logic import compute_status
from .models import Booking, Heartbeat


def utcnow():
    return datetime.now(timezone.utc)


def active_booking_pc_ids(db):
    """Return a set with the ids of all PCs that have an active (not ended) booking."""
    bookings = db.query(Booking).filter(Booking.state == "active", Booking.ends_at > utcnow()).all()

    pc_ids = set()
    for booking in bookings:
        pc_ids.add(booking.pc_id)
    return pc_ids


def pc_status(pc, booked_pc_ids):
    """free / busy / reserved / offline for one PC (see logic.compute_status)."""
    return compute_status(
        last_seen=pc.last_seen,
        user_logged_in=bool(pc.user_logged_in),
        idle_s=pc.idle_s or 0,
        has_active_booking=(pc.id in booked_pc_ids),
        now=utcnow(),
        offline_after_s=OFFLINE_AFTER_S,
        busy_idle_min=BUSY_IDLE_MIN,
    )


def lab_to_dict(lab):
    pc_range = None
    if lab.first_pc:
        pc_range = f"{lab.first_pc} to {lab.last_pc}"

    return {
        "id": lab.id,
        "name": lab.name,
        "pc_count": lab.pc_count,
        "subnet": lab.subnet,
        "gateway": lab.gateway,
        "pc_range": pc_range,
        "broadcast": lab.broadcast,
        "usable": lab.usable,
    }


def pc_to_dict(pc, status, lab_name, admin=False):
    data = {"id": pc.id, "hostname": pc.hostname, "lab": lab_name, "status": status}

    # the admin also sees the network details
    if admin:
        data["last_ip"] = pc.last_ip
        data["origin"] = pc.origin
        data["last_seen"] = pc.last_seen
        data["user_logged_in"] = pc.user_logged_in
        data["idle_s"] = pc.idle_s
        data["placed"] = pc.lab_id is not None   # False = its IP fits no lab, flag it
    return data


def housekeeping_once():
    """
    Runs in the background every CHECK_EVERY_S seconds (loop is in main.py):
      1. bookings whose 15 minutes are over become "expired"
      2. heartbeats older than HEARTBEAT_KEEP_DAYS days are deleted
    PC status itself is worked out on every read, so it needs no background job.
    """
    db = SessionLocal()
    try:
        now = utcnow()

        old_bookings = db.query(Booking).filter(Booking.state == "active", Booking.ends_at <= now).all()
        for booking in old_bookings:
            booking.state = "expired"

        cutoff = now - timedelta(days=HEARTBEAT_KEEP_DAYS)
        db.query(Heartbeat).filter(Heartbeat.received_at < cutoff).delete()

        db.commit()
    finally:
        db.close()
