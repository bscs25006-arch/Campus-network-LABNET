"""Create an admin user:  python create_admin.py admin@itu.edu.pk StrongPass123"""
import sys
from app.database import Base, engine, SessionLocal
from app.models import User
from app.security import hash_password

if len(sys.argv) != 3:
    sys.exit("usage: python create_admin.py <email> <password>")

Base.metadata.create_all(bind=engine)
db = SessionLocal()
email = sys.argv[1].lower()
if db.query(User).filter(User.email == email).first():
    sys.exit("That email already exists")
db.add(User(email=email, password_hash=hash_password(sys.argv[2]), role="admin"))
db.commit()
print("Admin created:", email)