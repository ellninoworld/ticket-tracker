from fastapi import FastAPI

from . import models  # noqa: F401  (registers the tables)
from .database import Base, engine
from .routes import auth, tickets

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ticket Tracker")
app.include_router(auth.router)
app.include_router(tickets.router)


@app.get("/")
def root():
    return {"status": "ok"}