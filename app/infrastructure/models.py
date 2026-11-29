from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
	"""Declarative base for SQLAlchemy persistence models."""

	pass


class ComplaintRecord(Base):
	"""Persisted complaint and its optional one-to-one triage decision."""

	__tablename__ = "complaints"

	id: Mapped[int] = mapped_column(primary_key=True)
	complaint_text: Mapped[str] = mapped_column(Text, nullable=False)
	customer_id: Mapped[Optional[str]] = mapped_column(String(255))
	order_id: Mapped[Optional[str]] = mapped_column(String(255))
	created_at: Mapped[datetime] = mapped_column(
		DateTime(timezone=True), server_default=func.now(), nullable=False
	)
	triage_decision: Mapped[Optional["TriageDecisionRecord"]] = relationship(
		back_populates="complaint",
		cascade="all, delete-orphan",
		uselist=False,
	)


class TriageDecisionRecord(Base):
	"""Persisted classification and provenance for a complaint."""

	__tablename__ = "triage_decisions"

	id: Mapped[int] = mapped_column(primary_key=True)
	complaint_id: Mapped[int] = mapped_column(
		ForeignKey("complaints.id", ondelete="CASCADE"), unique=True, nullable=False
	)
	category: Mapped[str] = mapped_column(String(32), nullable=False)
	assigned_team: Mapped[str] = mapped_column(String(32), nullable=False)
	priority: Mapped[str] = mapped_column(String(16), nullable=False)
	confidence: Mapped[float] = mapped_column(Float, nullable=False)
	reasoning: Mapped[str] = mapped_column(Text, nullable=False)
	source: Mapped[str] = mapped_column(String(16), nullable=False)
	provider: Mapped[Optional[str]] = mapped_column(String(128))
	model: Mapped[Optional[str]] = mapped_column(String(128))
	fallback_reason: Mapped[Optional[str]] = mapped_column(Text)
	created_at: Mapped[datetime] = mapped_column(
		DateTime(timezone=True), server_default=func.now(), nullable=False
	)
	complaint: Mapped["ComplaintRecord"] = relationship(back_populates="triage_decision")