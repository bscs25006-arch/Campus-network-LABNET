from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..config import COOKIE_SECURE, JWT_EXPIRE_MINUTES
from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..responses import ok
from ..schemas import RegisterIn, LoginIn, ChangePasswordIn
from ..security import hash_password, verify_password, create_token, encrypt_text, decrypt_text

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register")
def register(body: RegisterIn, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(email=email, password_hash=hash_password(body.password), role="user",
                phone_encrypted=encrypt_text(body.phone))
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok({"id": user.id, "email": user.email, "role": user.role}, 201)


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong email or password")
    token = create_token(user.id, user.role)
    resp = ok({"id": user.id, "email": user.email, "role": user.role})
    resp.set_cookie(
        "token", token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=JWT_EXPIRE_MINUTES * 60,
    )
    return resp


@router.post("/logout")
def logout():
    resp = ok({"message": "Logged out"})
    resp.delete_cookie("token", httponly=True, samesite="strict")
    return resp


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    phone = decrypt_text(user.phone_encrypted) if user.phone_encrypted else None
    return ok({"id": user.id, "email": user.email, "role": user.role, "phone": phone})


@router.post("/change-password")
def change_password(body: ChangePasswordIn, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is wrong")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    return ok({"message": "Password changed"})