from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import require_admin
from ..models import AccessLog, Booking, Campus, Heartbeat, Lab, Pc, User
from ..responses import ok
from ..schemas import CampusIn, LabIn, LabPatch, PcIn
from ..security import decrypt_text, hash_key, new_pc_key
from ..services import active_booking_pc_ids, lab_to_dict, pc_status, pc_to_dict
from ..vlsm import parse_block, plan_labs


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


    # ================= Aisha (tasks B2, B3): campus, labs, planner, PCs, bookings =================

    # ================= campus block =================

@router.get("/campus")
def get_campus(db: Session = Depends(get_db)):
    campus = db.query(Campus).first()
    if campus is None:
        return ok({"cidr": None})
    return ok({"cidr": campus.cidr})


@router.put("/campus")
def set_campus(body: CampusIn, db: Session = Depends(get_db)):
    """Set the campus address block, e.g. {"cidr": "10.13.0.0/24"}. There is only one."""
    try:
        network = parse_block(body.cidr)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    campus = db.query(Campus).first()
    if campus is None:
        db.add(Campus(cidr=str(network)))
    else:
        campus.cidr = str(network)
    db.commit()

    return ok({"cidr": str(network), "addresses": network.num_addresses})


# ================= labs =================

@router.get("/labs")
def all_labs(db: Session = Depends(get_db)):
    result = []
    for lab in db.query(Lab).order_by(Lab.id).all():
        result.append(lab_to_dict(lab))
    return ok(result)


@router.post("/labs")
def add_lab(body: LabIn, db: Session = Depends(get_db)):
    if db.query(Lab).filter(Lab.name == body.name).first():
        raise HTTPException(status_code=400, detail="A lab with that name already exists")

    lab = Lab(name=body.name, pc_count=body.pc_count)
    db.add(lab)
    db.commit()
    db.refresh(lab)
    return ok(lab_to_dict(lab), 201)


@router.patch("/labs/{lab_id}")
def edit_lab(lab_id: int, body: LabPatch, db: Session = Depends(get_db)):
    lab = db.get(Lab, lab_id)
    if lab is None:
        raise HTTPException(status_code=404, detail="Lab not found")

    if body.name is not None and body.name != lab.name:
        if db.query(Lab).filter(Lab.name == body.name).first():
            raise HTTPException(status_code=400, detail="A lab with that name already exists")
        lab.name = body.name

    if body.pc_count is not None:
        lab.pc_count = body.pc_count     # run POST /admin/plan again to get new subnets

    db.commit()
    return ok(lab_to_dict(lab))


@router.delete("/labs/{lab_id}")
def delete_lab(lab_id: int, db: Session = Depends(get_db)):
    lab = db.get(Lab, lab_id)
    if lab is None:
        raise HTTPException(status_code=404, detail="Lab not found")

    # PCs in this lab are kept, they just have no lab until the next check-in
    for pc in db.query(Pc).filter(Pc.lab_id == lab.id).all():
        pc.lab_id = None

    db.delete(lab)
    db.commit()
    return ok({"message": "Lab deleted"})


# ================= the subnet planner =================

@router.post("/plan")
def run_plan(db: Session = Depends(get_db)):
    """Run VLSM over all labs and save each lab's subnet, gateway, PC range and broadcast."""
    campus = db.query(Campus).first()
    if campus is None:
        raise HTTPException(status_code=400, detail="Set the campus block first (PUT /admin/campus)")

    labs = db.query(Lab).all()
    if not labs:
        raise HTTPException(status_code=400, detail="Add at least one lab first")

    lab_list = []
    for lab in labs:
        lab_list.append((lab.name, lab.pc_count))

    try:
        result = plan_labs(campus.cidr, lab_list)
    except ValueError as e:                 # e.g. "Campus block too small: 64 more addresses..."
        raise HTTPException(status_code=400, detail=str(e))

    # save the plan on each lab (lab names are unique, so we match by name)
    for lab in labs:
        for row in result:
            if row["name"] == lab.name:
                lab.subnet = row["subnet"]
                lab.gateway = row["gateway"]
                lab.first_pc = row["first_pc"]
                lab.last_pc = row["last_pc"]
                lab.broadcast = row["broadcast"]
                lab.usable = row["usable"]
    db.commit()

    return ok({"campus": campus.cidr, "labs": result})


# ================= PCs =================

@router.post("/pcs")
def register_pc(body: PcIn, db: Session = Depends(get_db)):
    """Register a PC and get its key. The key is shown ONCE and only its hash is stored."""
    if db.query(Pc).filter(Pc.hostname == body.hostname).first():
        raise HTTPException(status_code=400, detail="A PC with that hostname already exists")

    key = new_pc_key()
    pc = Pc(hostname=body.hostname, key_hash=hash_key(key))
    db.add(pc)
    db.commit()
    db.refresh(pc)

    return ok({"id": pc.id, "hostname": pc.hostname, "key": key}, 201)


@router.get("/pcs")
def all_pcs(db: Session = Depends(get_db)):
    booked = active_booking_pc_ids(db)

    lab_names = {}
    for lab in db.query(Lab).all():
        lab_names[lab.id] = lab.name

    result = []
    for pc in db.query(Pc).order_by(Pc.id).all():
        status = pc_status(pc, booked)
        result.append(pc_to_dict(pc, status, lab_names.get(pc.lab_id), admin=True))
    return ok(result)


@router.delete("/pcs/{pc_id}")
def delete_pc(pc_id: int, db: Session = Depends(get_db)):
    pc = db.get(Pc, pc_id)
    if pc is None:
        raise HTTPException(status_code=404, detail="PC not found")

    # delete the rows that point to this PC first, or the database refuses
    db.query(Booking).filter(Booking.pc_id == pc.id).delete()
    db.query(Heartbeat).filter(Heartbeat.pc_id == pc.id).delete()
    db.delete(pc)
    db.commit()
    return ok({"message": "PC deleted"})


# ================= all bookings =================

@router.get("/bookings")
def all_bookings(db: Session = Depends(get_db)):
    """The latest 200 bookings from every student. The phone is decrypted for the admin."""
    bookings = db.query(Booking).order_by(Booking.id.desc()).limit(200).all()

    result = []
    for booking in bookings:
        pc = db.get(Pc, booking.pc_id)
        student = db.get(User, booking.user_id)

        phone = None
        if student and student.phone_encrypted:
            phone = decrypt_text(student.phone_encrypted)

        result.append({
            "id": booking.id,
            "student": student.email if student else None,
            "phone": phone,
            "pc": pc.hostname if pc else None,
            "starts_at": booking.starts_at,
            "ends_at": booking.ends_at,
            "duration_min": booking.duration_min,
            "purpose": booking.purpose,
            "state": booking.state,
        })
    return ok(result)


