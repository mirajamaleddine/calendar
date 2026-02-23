import enum
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, Index, Integer, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base


class EventStatus(str, enum.Enum):
    confirmed = "confirmed"
    tentative = "tentative"
    cancelled = "cancelled"


# SQLAlchemy Enum type — create_type=False because the Alembic migration
# owns the "event_status" type in the database.
_status_enum = SAEnum(
    EventStatus,
    name="event_status",
    create_type=False,
    values_callable=lambda obj: [e.value for e in obj],
)


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        # Composite index: all user-scoped, time-range queries hit this.
        Index("ix_events_user_id_start_datetime", "user_id", "start_datetime"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,  # standalone index for simple user_id lookups
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    end_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    location: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    all_day: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[EventStatus] = mapped_column(
        _status_enum,
        nullable=False,
        default=EventStatus.confirmed,
    )
    # Stored as a JSON array of strings: ["alice@example.com", "bob@example.com"]
    participants: Mapped[List[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default="'[]'::jsonb",
    )
    reminder_minutes_before: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
    )
    # updated_at is also refreshed by the set_updated_at DB trigger defined
    # in the first Alembic migration, covering bulk updates that bypass the ORM.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
