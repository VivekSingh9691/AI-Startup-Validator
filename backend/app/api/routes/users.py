"""User profile API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication.dependencies import get_current_active_user
from app.database import get_db
from app.models import User
from app.schemas.auth import ChangePasswordRequest
from app.schemas.user import UserProfileResponse, UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user profile with stats."""
    service = UserService(db)
    return await service.get_profile(current_user.id)


@router.patch("/me", response_model=UserResponse)
async def update_profile(
    data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update user profile settings."""
    service = UserService(db)
    return await service.update_profile(current_user.id, data)


@router.post("/me/change-password", status_code=204)
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Change account password."""
    service = UserService(db)
    await service.change_password(current_user.id, data)
