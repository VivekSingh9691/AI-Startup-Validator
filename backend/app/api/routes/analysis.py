"""AI analysis API routes."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication.dependencies import get_current_active_user
from app.database import get_db
from app.models import User
from app.schemas.analysis import AnalysisRequest, AnalysisResponse, RunAllAnalysesResponse
from app.services.ai_service import AIService

router = APIRouter(prefix="/startups/{startup_id}/analyses", tags=["AI Analysis"])


@router.get("", response_model=list[AnalysisResponse])
async def list_analyses(
    startup_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List all analyses for a startup."""
    service = AIService(db)
    return await service.list_analyses(current_user.id, startup_id)


@router.post("/run", response_model=AnalysisResponse)
async def run_analysis(
    startup_id: uuid.UUID,
    data: AnalysisRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Run a single AI analysis module."""
    service = AIService(db)
    return await service.run_analysis(current_user.id, startup_id, data.analysis_type.value)


@router.post("/run-all", response_model=RunAllAnalysesResponse)
async def run_all_analyses(
    startup_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Run all 12 AI analysis modules."""
    service = AIService(db)
    return await service.run_all_analyses(current_user.id, startup_id)


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    startup_id: uuid.UUID,
    analysis_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific analysis result."""
    service = AIService(db)
    return await service.get_analysis(current_user.id, startup_id, analysis_id)
