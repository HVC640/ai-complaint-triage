
import asyncio

from app.ai.providers.gemini import GeminiProvider
from app.core.config import settings
from app.domain.models import Complaint

gemini_provider = GeminiProvider(settings)
complaint_text = "My order is late and I need it urgently."
complaint = Complaint(complaint_text=complaint_text)
print(f"Complaint text: {complaint.complaint_text}")


async def main():
    result = await gemini_provider.generate_structured(complaint)
    print(f"Category: {result.category}")
    print(f"Assigned Team: {result.assigned_team}")
    print(f"Priority: {result.priority}")
    print(f"Confidence: {result.confidence}")
    print(f"Reasoning: {result.reasoning}")

asyncio.run(main())