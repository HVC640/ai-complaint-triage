import unittest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.infrastructure.models import Base, ComplaintRecord, TriageDecisionRecord


class DatabaseModelTests(unittest.TestCase):
	def test_complaint_and_decision_persist_together(self):
		engine = create_engine("sqlite+pysqlite:///:memory:")
		Base.metadata.create_all(engine)
		try:
			with Session(engine) as session:
				complaint = ComplaintRecord(
					complaint_text="My order is late.",
					customer_id="customer-123",
					triage_decision=TriageDecisionRecord(
						category="delivery",
						assigned_team="logistics",
						priority="high",
						confidence=0.95,
						reasoning="The order has not arrived.",
						source="ai",
						provider="example-provider",
					),
				)
				session.add(complaint)
				session.commit()
				complaint_id = complaint.id

			with Session(engine) as session:
				persisted = session.scalar(
					select(ComplaintRecord).where(ComplaintRecord.id == complaint_id)
				)
				self.assertEqual(persisted.complaint_text, "My order is late.")
				self.assertEqual(persisted.triage_decision.assigned_team, "logistics")
				self.assertEqual(persisted.triage_decision.provider, "example-provider")
		finally:
			Base.metadata.drop_all(engine)
			engine.dispose()


if __name__ == "__main__":
	unittest.main()