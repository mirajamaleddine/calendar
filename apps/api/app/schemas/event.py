import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


EventStatusLiteral = Literal["confirmed", "tentative", "cancelled"]


class CreateEventRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=4000)
    start_at: datetime
    end_at: datetime
    all_day: bool = False
    status: EventStatusLiteral = "confirmed"
    location: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def end_after_start(self) -> "CreateEventRequest":
        if self.end_at <= self.start_at:
            raise ValueError("end_at must be after start_at")
        return self


class UpdateEventRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=4000)
    start_at: datetime | None = None
    end_at: datetime | None = None
    all_day: bool | None = None
    status: EventStatusLiteral | None = None
    location: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def end_after_start(self) -> "UpdateEventRequest":
        if self.start_at and self.end_at and self.end_at <= self.start_at:
            raise ValueError("end_at must be after start_at")
        return self


class EventResponse(BaseModel):
    id: uuid.UUID
    user_id: str
    title: str
    description: str | None
    start_at: datetime
    end_at: datetime
    all_day: bool
    status: str
    location: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ParseEventRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    timezone: str = "UTC"


class ParsedEventResponse(BaseModel):
    title: str
    description: str | None = None
    start_at: datetime
    end_at: datetime
    all_day: bool = False
    location: str | None = None
    duration_minutes: int | None = None
    confidence: float = Field(ge=0.0, le=1.0)
