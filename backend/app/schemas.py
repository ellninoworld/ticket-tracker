from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["Hardware", "Software", "Network", "Account", "Other"]
Priority = Literal["Low", "Medium", "High"]
Status = Literal["Open", "In Progress", "Resolved", "Closed"]


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=3)
    category: Category
    priority: Priority = "Medium"
    # Temporary: once login exists, this comes from the logged-in user.
    requester_id: int


class TicketUpdate(BaseModel):
    status: Optional[Status] = None
    assignee_id: Optional[int] = None
    resolution_note: Optional[str] = None


class CommentCreate(BaseModel):
    body: str = Field(min_length=1)
    # Temporary: once login exists, this comes from the logged-in user.
    author_id: int


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    author_id: int
    body: str
    created_at: datetime


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: str
    priority: str
    status: str
    requester_id: int
    assignee_id: Optional[int]
    resolution_note: Optional[str]
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]


class TicketDetail(TicketOut):
    comments: List[CommentOut] = []