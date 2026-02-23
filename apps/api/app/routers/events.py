import uuid
from datetime import datetime
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import CurrentUser
from app.models.event import Event, EventStatus
from app.schemas.common import ErrorResponse, SuccessResponse
from app.schemas.event import EventCreate, EventResponse, EventUpdate

router = APIRouter()

DB = Annotated[AsyncSession, Depends(get_db)]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _not_found(event_id: uuid.UUID) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"message": f"Event {event_id} not found.", "code": "NOT_FOUND"},
    )


async def _get_owned_event(
    db: AsyncSession, event_id: uuid.UUID, user_id: str
) -> Event:
    """Fetch an event by id scoped to user_id; raise 404 if missing or wrong owner."""
    result = await db.execute(
        select(Event).where(Event.id == event_id, Event.user_id == user_id)
    )
    event = result.scalar_one_or_none()
    if event is None:
        raise _not_found(event_id)
    return event


# ---------------------------------------------------------------------------
# GET /events
# ---------------------------------------------------------------------------

@router.get(
    "",
    response_model=SuccessResponse[List[EventResponse]],
    summary="List events for the current user",
)
async def list_events(
    user_id: CurrentUser,
    db: DB,
    from_dt: Optional[datetime] = Query(
        default=None,
        alias="from",
        description="Lower bound on start_datetime (ISO 8601, inclusive)",
    ),
    to_dt: Optional[datetime] = Query(
        default=None,
        alias="to",
        description="Upper bound on start_datetime (ISO 8601, inclusive)",
    ),
    q: Optional[str] = Query(
        default=None,
        max_length=200,
        description="Case-insensitive substring search across title, location, notes",
    ),
    event_status: Optional[EventStatus] = Query(
        default=None,
        alias="status",
        description="Filter by status: confirmed | tentative | cancelled",
    ),
) -> SuccessResponse[List[EventResponse]]:
    stmt = (
        select(Event)
        .where(Event.user_id == user_id)
        .order_by(Event.start_datetime.asc())
    )

    if from_dt is not None:
        stmt = stmt.where(Event.start_datetime >= from_dt)
    if to_dt is not None:
        stmt = stmt.where(Event.start_datetime <= to_dt)
    if q is not None:
        pattern = f"%{q}%"
        stmt = stmt.where(
            or_(
                Event.title.ilike(pattern),
                Event.location.ilike(pattern),
                Event.notes.ilike(pattern),
            )
        )
    if event_status is not None:
        stmt = stmt.where(Event.status == event_status)

    rows = (await db.execute(stmt)).scalars().all()
    data = [EventResponse.model_validate(row) for row in rows]
    return SuccessResponse(data=data, meta={"count": len(data)})


# ---------------------------------------------------------------------------
# POST /events
# ---------------------------------------------------------------------------

@router.post(
    "",
    response_model=SuccessResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new event",
)
async def create_event(
    body: EventCreate,
    user_id: CurrentUser,
    db: DB,
) -> SuccessResponse[EventResponse]:
    event = Event(user_id=user_id, **body.model_dump())
    db.add(event)
    await db.flush()   # write to DB, get server-generated defaults
    await db.refresh(event)
    return SuccessResponse(data=EventResponse.model_validate(event))


# ---------------------------------------------------------------------------
# PATCH /events/{event_id}
# ---------------------------------------------------------------------------

@router.patch(
    "/{event_id}",
    response_model=SuccessResponse[EventResponse],
    summary="Partially update an event",
    responses={404: {"model": ErrorResponse}},
)
async def update_event(
    event_id: uuid.UUID,
    body: EventUpdate,
    user_id: CurrentUser,
    db: DB,
) -> SuccessResponse[EventResponse]:
    event = await _get_owned_event(db, event_id, user_id)

    updates = body.model_dump(exclude_unset=True)
    if not updates:
        # Nothing to do — return current state immediately.
        return SuccessResponse(data=EventResponse.model_validate(event))

    for field, value in updates.items():
        setattr(event, field, value)

    await db.flush()
    await db.refresh(event)
    return SuccessResponse(data=EventResponse.model_validate(event))


# ---------------------------------------------------------------------------
# DELETE /events/{event_id}
# ---------------------------------------------------------------------------

@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an event",
    responses={404: {"model": ErrorResponse}},
)
async def delete_event(
    event_id: uuid.UUID,
    user_id: CurrentUser,
    db: DB,
) -> None:
    event = await _get_owned_event(db, event_id, user_id)
    await db.delete(event)
    await db.flush()
