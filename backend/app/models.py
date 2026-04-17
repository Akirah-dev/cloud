from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    pin_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    extension: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)
    did: Mapped[str | None] = mapped_column(
        String(32), index=True, nullable=True, unique=False
    )
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    calls: Mapped[list["Call"]] = relationship(back_populates="agent")


class Call(Base):
    __tablename__ = "calls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    call_id: Mapped[str | None] = mapped_column(
        String(128), index=True, nullable=True, unique=False
    )
    agent_id: Mapped[int | None] = mapped_column(
        ForeignKey("agents.id", ondelete="SET NULL"), nullable=True, index=True
    )
    agent_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    agent_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    caller_number: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    destination_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    virtual_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    call_start_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    call_end_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    call_pickup_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    call_hangup_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    agent_answer_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    total_duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ivr_duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transfer_duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    call_action: Mapped[str | None] = mapped_column(String(64), nullable=True)
    last_key_pressed: Mapped[str | None] = mapped_column(String(16), nullable=True)
    dtmf_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    recording_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    conference_uid: Mapped[str | None] = mapped_column(String(128), nullable=True)

    # Outbound click-to-call metadata we generated ourselves
    initiated_by_ctc: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ctc_priority: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ctc_custom_param_1: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ctc_custom_param_2: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ctc_custom_param_3: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Raw webhook payloads — useful for debugging / replay
    raw_payloads: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    agent: Mapped[Agent | None] = relationship(back_populates="calls")


class WebhookEvent(Base):
    """Raw audit log of every webhook received from Qkonnect."""

    __tablename__ = "webhook_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_type: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    call_id: Mapped[str | None] = mapped_column(String(128), index=True, nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    received_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
