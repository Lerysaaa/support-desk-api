from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.comment import Comment
from app.models.ticket import Ticket, TicketPriority, TicketStatus
from app.schemas.comment import CommentCreate, CommentRead
from app.schemas.ticket import TicketCreate, TicketRead, TicketUpdate
from app.services.tickets import (
    create_ticket,
    require_ticket,
    require_user,
    update_ticket,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket_endpoint(payload: TicketCreate, db: Session = Depends(get_db)) -> Ticket:
    return create_ticket(db, payload)


@router.get("", response_model=list[TicketRead])
def list_tickets(
    ticket_status: TicketStatus | None = Query(default=None, alias="status"),
    priority: TicketPriority | None = None,
    requester_id: int | None = Query(default=None, gt=0),
    assignee_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Ticket]:
    statement = select(Ticket)
    if ticket_status is not None:
        statement = statement.where(Ticket.status == ticket_status)
    if priority is not None:
        statement = statement.where(Ticket.priority == priority)
    if requester_id is not None:
        statement = statement.where(Ticket.requester_id == requester_id)
    if assignee_id is not None:
        statement = statement.where(Ticket.assignee_id == assignee_id)

    statement = statement.order_by(Ticket.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(statement))


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)) -> Ticket:
    return require_ticket(db, ticket_id)


@router.patch("/{ticket_id}", response_model=TicketRead)
def update_ticket_endpoint(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
) -> Ticket:
    ticket = require_ticket(db, ticket_id)
    return update_ticket(db, ticket, payload)


@router.post(
    "/{ticket_id}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
)
def add_comment(
    ticket_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db),
) -> Comment:
    ticket = require_ticket(db, ticket_id)
    require_user(db, payload.author_id, "Author")
    if ticket.status == TicketStatus.CLOSED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Comments cannot be added to a closed ticket",
        )

    comment = Comment(ticket_id=ticket.id, **payload.model_dump())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.get("/{ticket_id}/comments", response_model=list[CommentRead])
def list_comments(
    ticket_id: int,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Comment]:
    require_ticket(db, ticket_id)
    statement = (
        select(Comment)
        .where(Comment.ticket_id == ticket_id)
        .order_by(Comment.created_at)
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(statement))
