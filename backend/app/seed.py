"""Creates one test agent for LOCAL development. Run once with: python -m app.seed

Requesters create their own accounts with POST /auth/register.
Never use this password anywhere real."""
from . import models
from .database import Base, SessionLocal, engine
from .security import hash_password

AGENT_EMAIL = "agent@example.com"
AGENT_PASSWORD = "ChangeMe123!"

Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    exists = db.query(models.User).filter(models.User.email == AGENT_EMAIL).first()
    if exists:
        print("The test agent already exists. Nothing to do.")
    else:
        db.add(models.User(name="Test Agent", email=AGENT_EMAIL,
                           password_hash=hash_password(AGENT_PASSWORD), role="agent"))
        db.commit()
        print(f"Created test agent: {AGENT_EMAIL} / {AGENT_PASSWORD}")