"""User Pydantic schemas."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    """Shared user fields."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)


class UserCreate(UserBase):
    """User creation schema."""

    password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    """User profile update schema."""

    full_name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    bio: Optional[str] = Field(default=None, max_length=2000)
    avatar_url: Optional[str] = Field(default=None, max_length=512)
    dark_mode: Optional[bool] = None
    notifications_enabled: Optional[bool] = None


class UserResponse(UserBase):
    """Public user response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    is_verified: bool
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    dark_mode: bool
    notifications_enabled: bool
    created_at: datetime
    updated_at: datetime


class UserProfileResponse(UserResponse):
    """Extended profile with stats."""

    startup_count: int = 0
    report_count: int = 0
