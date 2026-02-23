"""
Pydantic v2 schemas for the Event domain.

Naming convention:
  EventCreate   — request body for POST /events
  EventUpdate   — request body for PATCH /events/:id  (all fields optional)
  EventResponse — response shape returned to clients
"""

import uuid
from datetime import datetime, timezone
from typing import Annotated, List, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from app.models.event import EventStatus


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _ensure_utc(dt: datetime) -> datetime:
    """Normalise an aware datetime to UTC; reject naive datetimes."""
    if dt.tzinfo is None:
        raise ValueError("Datetime must be timezone-aware (include UTC offset or Z).")
    return dt.astimezone(timezone.utc)


# ---------------------------------------------------------------------------
# EventCreate
# ---------------------------------------------------------------------------

class EventCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    notes: Optional[str] = Field(default=None, max_length=10_000)
    start_datetime: datetime
    end_datetime: datetime
    location: Optional[str] = Field(default=None, max_length=500)
    all_day: bool = False
    status: EventStatus = EventStatus.confirmed
    participants: List[str] = Field(default_factory=list, max_length=100)
    reminder_minutes_before: Optional[int] = Field(default=None, ge=0, le=40_320)

    @field_validator("start_datetime", "end_datetime", mode="after")
    @classmethod
    def normalise_to_utc(cls, v: datetime) -> datetime:
        return _ensure_utc(v)

    @model_validator(mode="after")
    def end_after_start(self) -> "EventCreate":
        if not self.all_day and self.end_datetime <= self.start_datetime:
            raise ValueError("end_datetime must be after start_datetime.")
        return self

    model_config = {"use_enum_values": True}


# ---------------------------------------------------------------------------
# EventUpdate
# ---------------------------------------------------------------------------

class EventUpdate(BaseModel):
    """All fields optional — only provided fields are applied."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    notes: Optional[str] = Field(default=None, max_length=10_000)
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    location: Optional[str] = Field(default=None, max_length=500)
    all_day: Optional[bool] = None
    status: Optional[EventStatus] = None
    participants: Optional[List[str]] = Field(default=None, max_length=100)
    reminder_minutes_before: Optional[int] = Field(default=None, ge=0, le=40_320)

    @field_validator("start_datetime", "end_datetime", mode="after")
    @classmethod
    def normalise_to_utc(cls, v: Optional[datetime]) -> Optional[datetime]:
        if v is None:
            return v
        return _ensure_utc(v)

    @model_validator(mode="after")
    def end_after_start(self) -> "EventUpdate":
        if (
            self.start_datetime is not None
            and self.end_datetime is not None
            and self.end_datetime <= self.start_datetime
        ):
            raise ValueError("end_datetime must be after start_datetime.")
        return self

    model_config = {"use_enum_values": True}


# ---------------------------------------------------------------------------
# EventResponse
# ---------------------------------------------------------------------------

class EventResponse(BaseModel):
    id: uuid.UUID
    user_id: str
    title: str
    notes: Optional[str]
    start_datetime: datetime
    end_datetime: datetime
    location: Optional[str]
    all_day: bool
    status: EventStatus
    participants: List[str]
    reminder_minutes_before: Optional[int]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "use_enum_values": True}


# ---------------------------------------------------------------------------
# AI parse schemas (used by POST /ai/parse-event)
# ---------------------------------------------------------------------------

class ParseEventRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    timezone: str = Field(default="UTC", max_length=64)


class ParsedEventResponse(BaseModel):
    title: str
    notes: Optional[str] = None
    start_datetime: datetime
    end_datetime: datetime
    all_day: bool = False
    location: Optional[str] = None
    participants: List[str] = Field(default_factory=list)
    duration_minutes: Optional[int] = None
    confidence: float = Field(ge=0.0, le=1.0)
