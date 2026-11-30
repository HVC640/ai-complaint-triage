import pytest
from pydantic import ValidationError

from app.domain.enums import Category, Priority, Team
from app.domain.models import Complaint, TriageDecision


def test_complaint_accepts_valid_input():
    complaint = Complaint(
        complaint_text="My order has not arrived."
    )

    assert complaint.complaint_text == "My order has not arrived."


def test_triage_decision_accepts_valid_input():
    decision = TriageDecision(
        category=Category.DELIVERY,
        assigned_team=Team.LOGISTICS,
        priority=Priority.HIGH,
        confidence=0.95,
        reasoning="The complaint concerns a delayed delivery.",
    )

    assert decision.category == Category.DELIVERY
    assert decision.confidence == 0.95


@pytest.mark.parametrize("confidence", [-0.1, 1.1])
def test_triage_decision_rejects_invalid_confidence(confidence):
    with pytest.raises(ValidationError):
        TriageDecision(
            category=Category.DELIVERY,
            assigned_team=Team.LOGISTICS,
            priority=Priority.HIGH,
            confidence=confidence,
            reasoning="Invalid confidence test.",
        )