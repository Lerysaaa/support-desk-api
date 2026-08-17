from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.ticket import Ticket, TicketStatus
from app.models.user import User
from app.schemas.ticket import TicketCreate, TicketUpdate

ALLOWED_STATUS_TRANSITIONS: dict[TicketStatus, set[TicketStatus]] = {
    TicketStatus.NEW: {TicketStatus.IN_PROGRESS, TicketStatus.CLOSED},
    TicketStatus.IN_PROGRESS: {TicketStatus.RESOLVED, TicketStatus.CLOSED},
    TicketStatus.RESOLVED: {TicketStatus.IN_PROGRESS, TicketStatus.CLOSED},
    TicketStatus.CLOSED: set(),
}


def require_user(db: Session, user_id: int, role: str = "User") -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{role} not found",
        )
    return user


def require_ticket(db: Session, ticket_id: int) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )
    return ticket


def create_ticket(db: Session, payload: TicketCreate) -> Ticket:
    require_user(db, payload.requester_id, "Requester")
    if payload.assignee_id is not None:
        require_user(db, payload.assignee_id, "Assignee")

    ticket = Ticket(**payload.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket(db: Session, ticket: Ticket, payload: TicketUpdate) -> Ticket:
    updates = payload.model_dump(exclude_unset=True)

    next_status = updates.get("status")
    if next_status is not None and next_status != ticket.status:
        allowed = ALLOWED_STATUS_TRANSITIONS[ticket.status]
        if next_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Status cannot change from {ticket.status} to {next_status}",
            )

    if "assignee_id" in updates and updates["assignee_id"] is not None:
        require_user(db, updates["assignee_id"], "Assignee")

    for field, value in updates.items():
        setattr(ticket, field, value)

    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket
