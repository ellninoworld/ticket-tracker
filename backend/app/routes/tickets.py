from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/tickets", tags=["tickets"])


def get_ticket_or_404(db: Session, ticket_id: int) -> models.Ticket:
    ticket = db.get(models.Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("", response_model=schemas.TicketOut, status_code=201)
def create_ticket(data: schemas.TicketCreate, db: Session = Depends(get_db)):
    if db.get(models.User, data.requester_id) is None:
        raise HTTPException(status_code=404, detail="Requester not found")
    ticket = models.Ticket(**data.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("", response_model=List[schemas.TicketOut])
def list_tickets(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    q: Optional[str] = None,
    db: Session = Depends(get_db),
):
    stmt = select(models.Ticket).order_by(models.Ticket.id.desc())
    if status:
        stmt = stmt.where(models.Ticket.status == status)
    if priority:
        stmt = stmt.where(models.Ticket.priority == priority)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(models.Ticket.title.ilike(like), models.Ticket.description.ilike(like))
        )
    return db.scalars(stmt).all()


@router.get("/{ticket_id}", response_model=schemas.TicketDetail)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    return get_ticket_or_404(db, ticket_id)


@router.patch("/{ticket_id}", response_model=schemas.TicketOut)
def update_ticket(
    ticket_id: int, data: schemas.TicketUpdate, db: Session = Depends(get_db)
):
    ticket = get_ticket_or_404(db, ticket_id)
    changes = data.model_dump(exclude_unset=True)

    if "assignee_id" in changes and changes["assignee_id"] is not None:
        if db.get(models.User, changes["assignee_id"]) is None:
            raise HTTPException(status_code=404, detail="Assignee not found")

    new_status = changes.get("status")
    if new_status == "Resolved":
        note = changes.get("resolution_note") or ticket.resolution_note
        if not note:
            raise HTTPException(
                status_code=400, detail="A resolution note is required to resolve a ticket"
            )
        ticket.resolved_at = datetime.now(timezone.utc).replace(tzinfo=None)

    for field, value in changes.items():
        setattr(ticket, field, value)

    db.commit()
    db.refresh(ticket)
    return ticket


@router.post("/{ticket_id}/comments", response_model=schemas.CommentOut, status_code=201)
def add_comment(
    ticket_id: int, data: schemas.CommentCreate, db: Session = Depends(get_db)
):
    get_ticket_or_404(db, ticket_id)
    if db.get(models.User, data.author_id) is None:
        raise HTTPException(status_code=404, detail="Author not found")
    comment = models.Comment(ticket_id=ticket_id, **data.model_dump())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment