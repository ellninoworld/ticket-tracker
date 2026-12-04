"""Creates two test users. Run once with: python -m app.seed"""
from . import models
from .database import Base, SessionLocal, engine

Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    if db.query(models.User).count() == 0:
        db.add(models.User(name="Test Requester", email="requester@example.com",
                           password_hash="not-a-real-hash", role="requester"))
        db.add(models.User(name="Test Agent", email="agent@example.com",
                           password_hash="not-a-real-hash", role="agent"))
        db.commit()
        print("Created 2 test users (ids 1 and 2).")
    else:
        print("Users already exist. Nothing to do.")