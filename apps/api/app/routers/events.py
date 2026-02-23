"""
Events router — placeholder implementation.

All routes are auth-gated via get_current_user.
Business logic will be delegated to an EventService once implemented.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import CurrentUser
from app.schemas.common import ErrorDetail, ErrorResponse, SuccessResponse
from app.schemas.event import CreateEventRequest, EventResponse, UpdateEventRequest

router = APIRouter()

# Type aliases for cleaner signatures
DB = Annotated[AsyncSession, Depends(get_db)]


@router.get(
    "",
    response_model=SuccessResponse[list[EventResponse]],
    summary="List events",
)
async def list_events(
    user_id: CurrentUser,
    _db: DB,
    from_: str | None = Query(default=None, alias="from", description="ISO 8601 start bound"),
    to: str | None = Query(default=None, description="ISO 8601 end bound"),
    q: str | None = Query(default=None, description="Full-text search query"),
    status: str | None = Query(default=None, description="Filter by status"),
) -> SuccessResponse[list[EventResponse]]:
    # TODO: implement EventService.list_events(user_id, filters)
    return SuccessResponse(data=[])


@router.post(
    "",
    response_model=SuccessResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create event",
)
async def create_event(
    body: CreateEventRequest,
    user_id: CurrentUser,
    _db: DB,
) -> SuccessResponse[EventResponse]:
    # TODO: implement EventService.create_event(user_id, body)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Not yet implemented",
    )


@router.patch(
    "/{event_id}",
    response_model=SuccessResponse[EventResponse],
    summary="Update event",
    responses={404: {"model": ErrorResponse}},
)
async def update_event(
    event_id: uuid.UUID,
    body: UpdateEventRequest,
    user_id: CurrentUser,
    _db: DB,
) -> SuccessResponse[EventResponse]:
    # TODO: implement EventService.update_event(user_id, event_id, body)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Not yet implemented",
    )


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete event",
    responses={404: {"model": ErrorResponse}},
)
async def delete_event(
    event_id: uuid.UUID,
    user_id: CurrentUser,
    _db: DB,
) -> None:
    # TODO: implement EventService.delete_event(user_id, event_id)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Not yet implemented",
    )
