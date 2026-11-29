from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.ai.providers.gemini import GeminiProvider
from app.core.config import settings
from app.services.triage_service import TriageService


@asynccontextmanager
async def lifespan(app: FastAPI):
    provider = GeminiProvider(settings=settings)
    triage_service = TriageService(provider)

    app.state.ai_provider = provider
    app.state.triage_service = triage_service

    try:
        yield
    finally:
        await provider.close()