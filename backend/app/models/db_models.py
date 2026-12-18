from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(30), default="citizen", nullable=False)  # citizen | clerk | admin
    department: Mapped[str | None] = mapped_column(String(60), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Petition(Base):
    __tablename__ = "petitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    petition_id: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)

    # Original & preprocessed text
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    cleaned_text: Mapped[str] = mapped_column(Text, nullable=False)

    # Language detection
    language_hint: Mapped[str | None] = mapped_column(String(32), nullable=True)
    detected_language: Mapped[str] = mapped_column(String(32), default="en", nullable=False)
    language_name: Mapped[str] = mapped_column(String(64), default="English", nullable=False)
    language_confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    is_supported_language: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Location metadata
    location: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    ward: Mapped[str | None] = mapped_column(String(80), nullable=True)
    city: Mapped[str | None] = mapped_column(String(80), nullable=True)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lng: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Citizen metadata
    citizen_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    citizen_contact: Mapped[str | None] = mapped_column(String(150), nullable=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    # AI Triage outputs
    predicted_department: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    department_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    department_probabilities_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)

    predicted_urgency: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    urgency_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    urgency_reason: Mapped[str] = mapped_column(Text, nullable=False)

    summary: Mapped[str] = mapped_column(Text, nullable=False)
    needs_human_review: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    review_reasons_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    model_mode: Mapped[str] = mapped_column(String(20), default="ml", nullable=False)

    # Clerk / Operational fields
    assigned_department: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    final_urgency: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    assigned_officer: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="Submitted", index=True, nullable=False)

    # Semantic embedding & duplicate detection
    embedding_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    duplicate_of_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    duplicates_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    actions: Mapped[list[ActionHistory]] = relationship(
        "ActionHistory", back_populates="petition", cascade="all, delete-orphan", order_by="ActionHistory.created_at.asc()"
    )
    notifications: Mapped[list[Notification]] = relationship(
        "Notification", back_populates="petition", cascade="all, delete-orphan", order_by="Notification.created_at.desc()"
    )


class ActionHistory(Base):
    __tablename__ = "action_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    petition_id: Mapped[str] = mapped_column(ForeignKey("petitions.petition_id"), index=True, nullable=False)
    actor_email: Mapped[str] = mapped_column(String(255), nullable=False)
    actor_role: Mapped[str] = mapped_column(String(30), nullable=False)
    action_type: Mapped[str] = mapped_column(String(60), nullable=False)
    old_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    new_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    petition: Mapped[Petition] = relationship("Petition", back_populates="actions")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    petition_id: Mapped[str] = mapped_column(ForeignKey("petitions.petition_id"), index=True, nullable=False)
    recipient_contact: Mapped[str | None] = mapped_column(String(150), nullable=True)
    channel: Mapped[str] = mapped_column(String(40), default="in_app", nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    petition: Mapped[Petition] = relationship("Petition", back_populates="notifications")
