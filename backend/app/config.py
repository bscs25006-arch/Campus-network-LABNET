import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
JWT_SECRET = os.getenv("JWT_SECRET", "")
FERNET_KEY = os.getenv("FERNET_KEY", "")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "20"))
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
SERVER_IP = os.getenv("SERVER_IP", "127.0.0.1")



# ---- LabNet timers (Aisha, task B4). Override in .env for a fast demo ----
HEARTBEAT_INTERVAL_S = int(os.getenv("HEARTBEAT_INTERVAL_S", "30"))  # agent checks in this often
OFFLINE_AFTER_S = int(os.getenv("OFFLINE_AFTER_S", "90"))            # 3 missed check-ins = offline
BOOKING_HOLD_MIN = int(os.getenv("BOOKING_HOLD_MIN", "15"))          # a booking lasts this long
BUSY_IDLE_MIN = int(os.getenv("BUSY_IDLE_MIN", "10"))                # idle this long = free again
CHECK_EVERY_S = int(os.getenv("CHECK_EVERY_S", "15"))                # background task runs this often
HEARTBEAT_KEEP_DAYS = int(os.getenv("HEARTBEAT_KEEP_DAYS", "7"))     # old heartbeats are deleted