import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models
from app.database import Base, get_db
from app.main import app
from app.security import create_access_token, hash_password

PASSWORD = "password123"
PASSWORD_HASH = hash_password(PASSWORD)  # computed once, because hashing is slow on purpose


@pytest.fixture()
def client():
    # A fresh in-memory database for every test, so tests never affect each other.
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False)
    Base.metadata.create_all(bind=engine)

    with TestingSession() as db:
        # id 1: requester, id 2: another requester, id 3: agent
        db.add(models.User(name="Requester", email="r1@example.com",
                           password_hash=PASSWORD_HASH, role="requester"))
        db.add(models.User(name="Other Requester", email="r2@example.com",
                           password_hash=PASSWORD_HASH, role="requester"))
        db.add(models.User(name="Agent", email="agent@example.com",
                           password_hash=PASSWORD_HASH, role="agent"))
        db.commit()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def headers_for(user_id: int) -> dict:
    return {"Authorization": f"Bearer {create_access_token(user_id)}"}


@pytest.fixture()
def requester(client):
    return headers_for(1)


@pytest.fixture()
def other_requester(client):
    return headers_for(2)


@pytest.fixture()
def agent(client):
    return headers_for(3)