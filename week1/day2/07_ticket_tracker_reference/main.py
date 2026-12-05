"""FastAPI entrypoint for the layered Ticket Tracker reference app.

Architecture split across 4 files:
- `schemas.py` -> Pydantic input/output validation models
- `db.py`      -> SQLite parameterized queries
- `main.py`    -> FastAPI HTTP routes (this file)
- `ui.py`      -> Streamlit frontend calling this API via httpx
"""

from contextlib import asynccontextmanager
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, status

import db
from schemas import Priority, Status, TicketCreate, TicketOut, TicketUpdate

# Load `.env` variables (like DB_PATH) before calling `os.getenv(...)`.
load_dotenv()

DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "class4_tickets.db"))


def create_app(db_path: Path | None = None) -> FastAPI:
    """Application factory so pytest can inject an isolated temporary SQLite path (`tmp_path`)."""
    resolved_db = db_path or DEFAULT_DB_PATH
    if db_path is not None:
        db.init_db(resolved_db)

    # What is `@asynccontextmanager` + `lifespan`?
    # FastAPI runs code BEFORE `yield` once when the server starts up (great for creating DB tables),
    # and runs any code AFTER `yield` once when the server shuts down (Ctrl+C).
    # Mental model: like `beforeAll` / `afterAll` in JS tests or `IHostedService` in C#.
    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        db.init_db(resolved_db)
        yield  # Server handles requests while paused here; shutdown cleanup would go below `yield`.

    application = FastAPI(title="Class 4 Ticket Tracker API", version="1.0.0", lifespan=lifespan)
    # `application.state` is a built-in bag for storing app-wide config (like the active DB path).
    application.state.db_path = resolved_db

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/tickets", response_model=list[TicketOut])
    def get_tickets(
        # `Query(...)` reads optional URL query params like `/tickets?priority=high&status=open`.
        # `alias="status"` lets the URL use `?status=open` while avoiding shadowing `fastapi.status`.
        priority: Priority | None = Query(default=None),
        status_filter: Status | None = Query(default=None, alias="status"),
    ) -> list[dict]:
        return db.list_tickets(application.state.db_path, priority=priority, status=status_filter)

    @application.post("/tickets", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
    def post_ticket(payload: TicketCreate) -> dict:
        # FastAPI already validated `payload` against `TicketCreate` before this line runs.
        if not payload.title.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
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


# Default FastAPI instance loaded by `uvicorn main:app --reload`.
app = create_app()
