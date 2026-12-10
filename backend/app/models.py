from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from .database import Base


def now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)          # bcrypt
    role = Column(String(10), nullable=False, default="user")     # user (student) | admin (lab admin)
    phone_encrypted = Column(Text, nullable=True)                 # Fernet token
    created_at = Column(DateTime(timezone=True), default=now)


class Campus(Base):
    __tablename__ = "campus"
    id = Column(Integer, primary_key=True)
    cidr = Column(String(50), nullable=False)                     # e.g. 10.13.0.0/24


class Lab(Base):
    __tablename__ = "labs"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    pc_count = Column(Integer, nullable=False)
    subnet = Column(String(50))          # filled by the planner
    gateway = Column(String(45))
    first_pc = Column(String(45))
    last_pc = Column(String(45))
    broadcast = Column(String(45))
    usable = Column(Integer)


class Pc(Base):
    __tablename__ = "pcs"
    id = Column(Integer, primary_key=True)
    hostname = Column(String(50), unique=True, nullable=False)
    key_hash = Column(String(64), unique=True, nullable=False)    # the key itself is never stored
    lab_id = Column(Integer, ForeignKey("labs.id"), nullable=True)  # worked out from the IP
    last_ip = Column(String(45))
    origin = Column(String(6))                                    # LOCAL | REMOTE
    last_seen = Column(DateTime(timezone=True))
    user_logged_in = Column(Boolean, default=False)
    idle_s = Column(Integer, default=0)


class Heartbeat(Base):
    __tablename__ = "heartbeats"
    id = Column(Integer, primary_key=True)
    pc_id = Column(Integer, ForeignKey("pcs.id"), nullable=False, index=True)
    received_at = Column(DateTime(timezone=True), default=now, index=True)
    ip = Column(String(45), nullable=False)
    user_logged_in = Column(Boolean, nullable=False)
    idle_s = Column(Integer, nullable=False)


class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pc_id = Column(Integer, ForeignKey("pcs.id"), nullable=False)
    starts_at = Column(DateTime(timezone=True), default=now)
    ends_at = Column(DateTime(timezone=True), nullable=False)
    state = Column(String(10), nullable=False, default="active")  # active | used | expired | cancelled
    duration_min = Column(Integer, nullable=False, default=15)     # 15, 30 or 60 (chosen on the form)
    purpose = Column(String(200), nullable=False, default="")      # why the student needs the PC


class AccessLog(Base):
    __tablename__ = "access_logs"
    id = Column(Integer, primary_key=True)
    client_ip = Column(String(45), nullable=False, index=True)
    client_port = Column(Integer)
    origin = Column(String(6), nullable=False)
    method = Column(String(10), nullable=False)
    endpoint = Column(String(255), nullable=False)
    status_code = Column(Integer, nullable=False)
    response_ms = Column(Integer)
    user_id = Column(Integer, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=now, index=True)