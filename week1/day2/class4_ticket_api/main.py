"""FastAPI application for the Class 4 Ticket Tracker live demo."""

from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, status

from . import db
from .schemas import Priority, Status, TicketCreate, TicketOut, TicketUpdate

DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "class4_tickets.db"))


def create_app(db_path: Path | None = None) -> FastAPI:
    """Application factory so tests can inject an isolated temporary SQLite path."""
    resolved_db = db_path or DEFAULT_DB_PATH
    if db_path is not None:
        db.init_db(resolved_db)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        db.init_db(resolved_db)
        yield

    application = FastAPI(title="Class 4 Ticket Tracker API", version="1.0.0", lifespan=lifespan)
    application.state.db_path = resolved_db

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/tickets", response_model=list[TicketOut])
    def get_tickets(
        priority: Priority | None = Query(default=None),
        status_filter: Status | None = Query(default=None, alias="status"),
    ) -> list[dict]:
        return db.list_tickets(application.state.db_path, priority=priority, status=status_filter)

    @application.post("/tickets", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
    def post_ticket(payload: TicketCreate) -> dict:
        if not payload.title.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Title cannot be blank whitespace.",
            )
        return db.create_ticket(
            application.state.db_path,
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
        )

    @application.get("/tickets/{ticket_id}", response_model=TicketOut)
    def get_single_ticket(ticket_id: int) -> dict:
        ticket = db.get_ticket(application.state.db_path, ticket_id)
        if ticket is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        return ticket

    @application.patch("/tickets/{ticket_id}", response_model=TicketOut)
    def patch_ticket(ticket_id: int, payload: TicketUpdate) -> dict:
        updated = db.update_ticket(
            application.state.db_path,
            ticket_id=ticket_id,
            status=payload.status,
            priority=payload.priority,
        )
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        return updated

    return application


app = create_app()
