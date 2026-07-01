"""Report API routes."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication.dependencies import get_current_active_user
from app.database import get_db
from app.models import User
from app.schemas.report import ReportCreate, ReportListResponse, ReportResponse
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("", response_model=ReportResponse, status_code=201)
async def create_report(
    startup_id: uuid.UUID = Query(...),
    data: ReportCreate = ...,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate and save a validation report."""
    service = ReportService(db)
    return await service.create_report(current_user.id, startup_id, data)


@router.get("", response_model=ReportListResponse)
async def list_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    startup_id: Optional[uuid.UUID] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List reports with search and filter."""
    service = ReportService(db)
    return await service.list_reports(current_user.id, page, page_size, search, startup_id)


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get report details."""
    service = ReportService(db)
    return await service.get_report(current_user.id, report_id)


@router.get("/{report_id}/download")
async def download_report(
    report_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Download report as PDF."""
    service = ReportService(db)
    pdf_bytes, filename = await service.generate_pdf_bytes(current_user.id, report_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete("/{report_id}", status_code=204)
async def delete_report(
    report_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a report."""
    service = ReportService(db)
    await service.delete_report(current_user.id, report_id)
