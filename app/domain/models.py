from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums import Category, DecisionSource, Priority, Team


class Complaint(BaseModel):
	"""Incoming customer complaint and optional customer or order identifiers."""

	model_config = ConfigDict(str_strip_whitespace=True)

	complaint_text: str = Field(min_length=1)
	customer_id: Optional[str] = None
	order_id: Optional[str] = None


class TriageDecision(BaseModel):
	"""Classification, urgency, confidence, and reasoning for a complaint."""

	category: Category
	assigned_team: Team
	priority: Priority
	confidence: float = Field(ge=0, le=1)
	reasoning: str = Field(min_length=1, max_length=2_000)


class DecisionMetadata(BaseModel):
	"""Provider and source details describing how a decision was produced."""

	source: DecisionSource
	provider: Optional[str] = None
	model: Optional[str] = None
	fallback_reason: Optional[str] = None


class TriageResult(BaseModel):
	"""Complete triage output combining a decision with its metadata."""

	decision: TriageDecision
	metadata: DecisionMetadata
