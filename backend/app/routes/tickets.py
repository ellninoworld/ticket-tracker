from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user, require_agent

router = APIRouter(prefix="/tickets", tags=["tickets"])


def get_visible_ticket_or_404(db: Session, ticket_id: int, user: models.User) -> models.Ticket:
    """Agents can see every ticket. Requesters only see their own.
    We return 404 (not 403) so a requester cannot even tell that another ticket exists."""
    ticket = db.get(models.Ticket, ticket_id)
    if ticket is None or (user.role != "agent" and ticket.requester_id != user.id):
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("", response_model=schemas.TicketOut, status_code=201)
def create_ticket(
    data: schemas.TicketCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    ticket = models.Ticket(**data.model_dump(), requester_id=user.id)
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
    user: models.User = Depends(get_current_user),
):
    stmt = (
        select(models.Ticket)
        .options(selectinload(models.Ticket.requester), selectinload(models.Ticket.assignee))
        .order_by(models.Ticket.id.desc())
    )
    if user.role != "agent":
        stmt = stmt.where(models.Ticket.requester_id == user.id)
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
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return get_visible_ticket_or_404(db, ticket_id, user)


@router.patch("/{ticket_id}", response_model=schemas.TicketOut)
def update_ticket(
    ticket_id: int,
    data: schemas.TicketUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_agent),
):
    ticket = get_visible_ticket_or_404(db, ticket_id, user)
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
    ticket_id: int,
    data: schemas.CommentCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    get_visible_ticket_or_404(db, ticket_id, user)
    comment = models.Comment(ticket_id=ticket_id, author_id=user.id, body=data.body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment