"""User data access layer."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Startup, User
from app.schemas.user import UserCreate, UserUpdate


class UserRepository:
    """Repository for User CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        result = await self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(select(User).where(User.email == email.lower()))
        return result.scalar_one_or_none()

    async def get_by_google_id(self, google_id: str) -> Optional[User]:
        result = await self.session.execute(select(User).where(User.google_id == google_id))
        return result.scalar_one_or_none()

    async def create(
        self,
        data: UserCreate,
        hashed_password: Optional[str] = None,
        *,
        auth_provider: str = "local",
        google_id: Optional[str] = None,
        is_verified: bool = False,
        avatar_url: Optional[str] = None,
    ) -> User:
        user = User(
            email=data.email.lower(),
            hashed_password=hashed_password,
            full_name=data.full_name,
            auth_provider=auth_provider,
            google_id=google_id,
            is_verified=is_verified,
            avatar_url=avatar_url,
        )
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def update(self, user: User, data: UserUpdate) -> User:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def mark_verified(self, user: User) -> User:
        user.is_verified = True
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def update_password(self, user: User, hashed_password: str) -> User:
        user.hashed_password = hashed_password
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def get_profile_stats(self, user_id: uuid.UUID) -> tuple[int, int]:
        startup_count = await self.session.scalar(
            select(func.count()).select_from(Startup).where(Startup.user_id == user_id)
        )
        return startup_count or 0, 0
