from fastapi import FastAPI

from app.api.routes.triage import router as triage_router
from app.core.lifespan import lifespan

app = FastAPI(
    title="AI Complaint Triage",
    description="AI-powered customer complaint classification and routing.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(triage_router)


@app.get("/health")
async def health():
    return {"status": "ok"}