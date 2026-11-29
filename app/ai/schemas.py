from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums import Category, Priority, Team


class AIProviderResponse(BaseModel):
	"""Validated classification payload expected from an AI provider."""

	model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

	category: Category
	assigned_team: Team
	priority: Priority
	confidence: float = Field(ge=0, le=1)
	reasoning: str = Field(min_length=1, max_length=2_000)