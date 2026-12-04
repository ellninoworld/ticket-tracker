from fastapi import FastAPI

app = FastAPI(title="Ticket Tracker")


@app.get("/")
def root():
    return {"status": "ok"}