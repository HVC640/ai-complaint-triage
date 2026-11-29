from app.ai.base import AIProvider
from app.domain.enums import DecisionSource
from app.domain.models import (
    Complaint,
    DecisionMetadata,
    TriageResult,
)


class TriageService:

    def __init__(self, ai_provider: AIProvider):
        self.ai_provider = ai_provider

    async def triage(self, complaint: Complaint) -> TriageResult:
        decision = await self.ai_provider.generate_structured(complaint)

        metadata = DecisionMetadata(
            source=DecisionSource.AI,
            provider=self.ai_provider.__class__.__name__,
            model=self.ai_provider.model,
        )

        return TriageResult(
            decision=decision,
            metadata=metadata,
        )