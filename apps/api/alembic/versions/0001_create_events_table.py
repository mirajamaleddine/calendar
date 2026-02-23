"""create events table

Revision ID: 0001
Revises:
Create Date: 2026-02-23

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ------------------------------------------------------------------
    # 1. Native enum type
    #    We create it explicitly so the ENUM object in the model can use
    #    create_type=False — a single source of truth for the type.
    # ------------------------------------------------------------------
    event_status_enum = postgresql.ENUM(
        "confirmed",
        "tentative",
        "cancelled",
        name="event_status",
    )
    event_status_enum.create(op.get_bind(), checkfirst=True)

    # ------------------------------------------------------------------
    # 2. Events table
    # ------------------------------------------------------------------
    op.create_table(
        "events",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "start_datetime",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column(
            "end_datetime",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column("location", sa.String(length=500), nullable=True),
        sa.Column("all_day", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column(
            "status",
            # Re-use the type we just created; do NOT let SQLAlchemy try to
            # create it again.
            postgresql.ENUM(
                "confirmed",
                "tentative",
                "cancelled",
                name="event_status",
                create_type=False,
            ),
            nullable=False,
            server_default="confirmed",
        ),
        sa.Column(
            "participants",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("reminder_minutes_before", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.PrimaryKeyConstraint("id", name="pk_events"),
    )

    # ------------------------------------------------------------------
    # 3. Indexes
    # ------------------------------------------------------------------
    # Standalone index — fast single-column lookups & FK-style joins.
    op.create_index("ix_events_user_id", "events", ["user_id"])

    # Composite index — covers all time-range queries scoped to a user.
    op.create_index(
        "ix_events_user_id_start_datetime",
        "events",
        ["user_id", "start_datetime"],
    )

    # ------------------------------------------------------------------
    # 4. updated_at trigger
    #    Ensures updated_at is always refreshed at the DB level, even for
    #    bulk updates that bypass the ORM's onupdate hook.
    # ------------------------------------------------------------------
    op.execute(
        """
        CREATE OR REPLACE FUNCTION set_updated_at()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            NEW.updated_at = now();
            RETURN NEW;
        END;
        $$;
        """
    )

    op.execute(
        """
        CREATE TRIGGER trg_events_set_updated_at
        BEFORE UPDATE ON events
        FOR EACH ROW
        EXECUTE FUNCTION set_updated_at();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_events_set_updated_at ON events;")
    op.execute("DROP FUNCTION IF EXISTS set_updated_at();")

    op.drop_index("ix_events_user_id_start_datetime", table_name="events")
    op.drop_index("ix_events_user_id", table_name="events")
    op.drop_table("events")

    postgresql.ENUM(
        "confirmed",
        "tentative",
        "cancelled",
        name="event_status",
    ).drop(op.get_bind(), checkfirst=True)
