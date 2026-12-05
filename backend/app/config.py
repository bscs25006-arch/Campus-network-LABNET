import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
JWT_SECRET = os.getenv("JWT_SECRET", "")
FERNET_KEY = os.getenv("FERNET_KEY", "")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "20"))
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
SERVER_IP = os.getenv("SERVER_IP", "127.0.0.1")