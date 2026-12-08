from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from cryptography.fernet import Fernet
from .config import JWT_SECRET, JWT_EXPIRE_MINUTES, FERNET_KEY


# ---- passwords (bcrypt) ----
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:
        return False


# ---- JWT (HS256, signed, NOT encrypted) ----
def create_token(user_id: int, role: str) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(claims, JWT_SECRET, algorithm="HS256")


def decode_token(token: str) -> dict:
    """Raises jwt.PyJWTError if the signature is wrong or the token expired."""
    return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])


# ---- Fernet (encryption at rest) ----
def _fernet() -> Fernet:
    return Fernet(FERNET_KEY.encode())


def encrypt_text(plain: str) -> str:
    return _fernet().encrypt(plain.encode()).decode()


def decrypt_text(token: str) -> str:
    return _fernet().decrypt(token.encode()).decode()






# ---- PC keys (Aisha, task B3) ----
# A PC key is long and random, so a fast SHA-256 hash is enough (passwords need bcrypt).
# Only the hash is stored; the key itself is shown to the admin once.
import hashlib
import secrets


def new_pc_key() -> str:
    return secrets.token_urlsafe(32)


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()