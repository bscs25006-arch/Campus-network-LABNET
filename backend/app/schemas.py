from pydantic import BaseModel, Field

EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
PHONE = r"^\+?[0-9]{10,15}$"


class RegisterIn(BaseModel):
    email: str = Field(pattern=EMAIL, max_length=255)
    password: str = Field(min_length=8, max_length=72)   # bcrypt limit is 72 bytes
    phone: str = Field(pattern=PHONE)                    # encrypted with Fernet before saving


class LoginIn(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(max_length=72)


class ChangePasswordIn(BaseModel):
    current_password: str = Field(max_length=72)
    new_password: str = Field(min_length=8, max_length=72)



# ---- LabNet inputs (Aisha: planner, PCs, heartbeats, bookings) ----
class CampusIn(BaseModel):
    cidr: str = Field(min_length=7, max_length=50)            # e.g. 10.13.0.0/24


class LabIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    pc_count: int = Field(ge=1, le=10000)


class LabPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    pc_count: int | None = Field(default=None, ge=1, le=10000)


class PcIn(BaseModel):
    hostname: str = Field(min_length=1, max_length=50)


class HeartbeatIn(BaseModel):
    hostname: str = Field(min_length=1, max_length=50)
    user_logged_in: bool
    idle_s: int = Field(ge=0, le=100_000_000)


class BookingIn(BaseModel):
    pc_id: int = Field(ge=1)
    duration_min: int = Field(default=15)                     # 15, 30 or 60
    purpose: str = Field(min_length=3, max_length=200)        # e.g. "DCN lab assignment"