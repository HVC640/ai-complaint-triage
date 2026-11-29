import unittest

from pydantic import ValidationError

from app.domain.enums import Category, DecisionSource, Priority, Team
from app.domain.models import Complaint, DecisionMetadata, TriageDecision, TriageResult


class DomainModelTests(unittest.TestCase):
	def test_complaint_requires_nonempty_text_and_strips_whitespace(self):
		complaint = Complaint(complaint_text="  Package arrived late.  ")

		self.assertEqual(complaint.complaint_text, "Package arrived late.")
		with self.assertRaises(ValidationError):
			Complaint(complaint_text="   ")

	def test_triage_result_accepts_valid_decision_and_metadata(self):
		result = TriageResult(
			decision=TriageDecision(
				category=Category.DELIVERY,
				assigned_team=Team.LOGISTICS,
				priority=Priority.HIGH,
				confidence=1.0,
				reasoning="The order has not arrived.",
			),
			metadata=DecisionMetadata(
				source=DecisionSource.AI,
				provider="example-provider",
			),
		)

		self.assertEqual(result.decision.category, Category.DELIVERY)
		self.assertEqual(result.metadata.source, DecisionSource.AI)

	def test_triage_decision_rejects_confidence_outside_zero_to_one(self):
		for confidence in (-0.01, 1.01):
			with self.subTest(confidence=confidence):
				with self.assertRaises(ValidationError):
					TriageDecision(
						category=Category.OTHER,
						assigned_team=Team.GENERAL_SUPPORT,
						priority=Priority.LOW,
						confidence=confidence,
						reasoning="Unclassified complaint.",
					)


if __name__ == "__main__":
	unittest.main()