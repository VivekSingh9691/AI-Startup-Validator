"""Startup submission API routes."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication.dependencies import get_current_active_user
from app.database import get_db
from app.models import User
from app.schemas.startup import StartupCreate, StartupListResponse, StartupResponse, StartupUpdate
from app.services.startup_service import StartupService

router = APIRouter(prefix="/startups", tags=["Startups"])


@router.post("", response_model=StartupResponse, status_code=status.HTTP_201_CREATED)
async def create_startup(
    data: StartupCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a new startup for validation."""
    service = StartupService(db)
    return await service.create(current_user.id, data)


@router.get("", response_model=StartupListResponse)
async def list_startups(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    industry: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List user's startups with pagination and filters."""
    service = StartupService(db)
    return await service.list(current_user.id, page, page_size, search, industry)


@router.get("/{startup_id}", response_model=StartupResponse)
async def get_startup(
    startup_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single startup by ID."""
    service = StartupService(db)
    return await service.get(current_user.id, startup_id)


@router.patch("/{startup_id}", response_model=StartupResponse)
async def update_startup(
    startup_id: uuid.UUID,
    data: StartupUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update startup details."""
    service = StartupService(db)
    return await service.update(current_user.id, startup_id, data)


@router.delete("/{startup_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_startup(
    startup_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a startup and all related data."""
    service = StartupService(db)
    await service.delete(current_user.id, startup_id)
