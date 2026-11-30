from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.dependencies import get_triage_service
from app.api.routes.triage import router
from app.domain.enums import Category, DecisionSource, Priority, Team
from app.domain.models import (
    Complaint,
    DecisionMetadata,
    TriageDecision,
    TriageResult,
)


class FakeTriageService:

    async def triage(self, complaint: Complaint) -> TriageResult:
        return TriageResult(
            decision=TriageDecision(
                category=Category.DELIVERY,
                assigned_team=Team.LOGISTICS,
                priority=Priority.HIGH,
                confidence=0.95,
                reasoning="The order is delayed.",
            ),
            metadata=DecisionMetadata(
                source=DecisionSource.AI,
                provider="FakeAIProvider",
            ),
        )


def test_triage_endpoint():
    test_app = FastAPI()
    test_app.include_router(router)

    test_app.dependency_overrides[get_triage_service] = (
        lambda: FakeTriageService()
    )

    with TestClient(test_app) as client:
        response = client.post(
            "/triage",
            json={
                "complaint_text": "My order is late.",
                "customer_id": "C123",
                "order_id": "O456",
            },
        )

    assert response.status_code == 200

    body = response.json()

    assert body["decision"]["category"] == "delivery"
    assert body["decision"]["assigned_team"] == "logistics"
    assert body["metadata"]["provider"] == "FakeAIProvider"