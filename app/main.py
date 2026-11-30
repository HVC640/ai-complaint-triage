from fastapi import FastAPI

from app.ai.exceptions import AIProviderError
from app.api.exception_handlers import ai_provider_exception_handler
from app.api.routes.triage import router as triage_router
from app.core.lifespan import lifespan

app = FastAPI(
    title="AI Complaint Triage",
    description="AI-powered customer complaint classification and routing.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_exception_handler(AIProviderError, ai_provider_exception_handler)
app.include_router(triage_router)


@app.get("/health")
async def health():
    return {"status": "ok"}