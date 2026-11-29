from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_triage_service
from app.domain.models import Complaint, TriageResult
from app.services.triage_service import TriageService

router = APIRouter()

TriageServiceDependency = Annotated[
    TriageService,
    Depends(get_triage_service),
]


@router.post("/triage", response_model=TriageResult)
async def triage_complaint(
    complaint: Complaint,
    triage_service: TriageServiceDependency,
) -> TriageResult:
    return await triage_service.triage(complaint)