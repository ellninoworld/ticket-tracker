from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models  # noqa: F401  (registers the tables)
from .database import Base, engine
from .routes import auth, tickets

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ticket Tracker")

# Lets the React app (running on another port) talk to this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(tickets.router)


@app.get("/")
def root():
    return {"status": "ok"}