from database import SessionLocal, engine
from models import User, Base
from auth import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()

if db.query(User).filter(User.username == "admin").first():
    print("Admin sudah ada.")
else:
    admin = User(
        username        = "admin",
        hashed_password = hash_password("admin123"),
        role            = "admin",
    )
    db.add(admin)
    db.commit()
    print("Admin berhasil dibuat  →  username: admin | password: admin123")

db.close()