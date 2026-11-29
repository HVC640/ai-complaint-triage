import unittest

from pydantic import ValidationError

from app.ai.schemas import AIProviderResponse
from app.domain.enums import Category, Priority, Team


class AIProviderResponseTests(unittest.TestCase):
	def test_parses_valid_provider_response(self):
		response = AIProviderResponse.model_validate(
			{
				"category": "billing",
				"assigned_team": "billing_support",
				"priority": "medium",
				"confidence": 0.9,
				"reasoning": "The customer disputes a charge.",
			}
		)

		self.assertEqual(response.category, Category.BILLING)
		self.assertEqual(response.assigned_team, Team.BILLING_SUPPORT)
		self.assertEqual(response.priority, Priority.MEDIUM)

	def test_rejects_invalid_confidence_and_unexpected_fields(self):
		valid_response = {
			"category": "billing",
			"assigned_team": "billing_support",
			"priority": "medium",
			"confidence": 0.9,
			"reasoning": "The customer disputes a charge.",
		}
		with self.assertRaises(ValidationError):
			AIProviderResponse.model_validate({**valid_response, "confidence": 1.2})
		with self.assertRaises(ValidationError):
			AIProviderResponse.model_validate({**valid_response, "extra": "unexpected"})


if __name__ == "__main__":
	unittest.main()