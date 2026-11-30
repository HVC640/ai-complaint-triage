from abc import ABC, abstractmethod
from app.domain.models import Complaint, TriageDecision

class AIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    async def generate_structured(
        self,
        complaint: Complaint,
    ) -> TriageDecision:
        ...
    
    @abstractmethod
    async def close(self) -> None:
        ...