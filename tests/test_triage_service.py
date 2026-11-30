import asyncio

from app.ai.base import AIProvider
from app.domain.enums import Category, DecisionSource, Priority, Team
from app.domain.models import Complaint, TriageDecision
from app.services.triage_service import TriageService


class FakeAIProvider(AIProvider):
    model = "fake-model"

    async def generate_structured(
        self,
        complaint: Complaint,
    ) -> TriageDecision:

        return TriageDecision(
            category=Category.DELIVERY,
            assigned_team=Team.LOGISTICS,
            priority=Priority.HIGH,
            confidence=0.95,
            reasoning="The order is delayed.",
        )
    
    async def close(self) -> None:
        """Close any resources if needed."""
        pass  # No resources to close in this fake provider

def test_triage_service_returns_expected_result():
    service = TriageService(ai_provider=FakeAIProvider())

    complaint = Complaint(
        complaint_text="My order is late."
    )

    result = asyncio.run(service.triage(complaint))

    assert result.decision.category == Category.DELIVERY
    assert result.decision.assigned_team == Team.LOGISTICS
    assert result.metadata.source == DecisionSource.AI
    assert result.metadata.provider == "FakeAIProvider"