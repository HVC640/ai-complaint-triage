from fastapi import Request

from app.ai.base import AIProvider
from app.services.triage_service import TriageService


def get_triage_service(request: Request) -> TriageService:
    """Dependency to provide a TriageService instance."""
    return request.app.state.triage_service

def get_ai_provider(request: Request) -> AIProvider:
    """Dependency to provide the AI provider instance."""
    return request.app.state.ai_provider