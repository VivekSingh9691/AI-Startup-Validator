"""Startup submission business logic."""

import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.startup_repository import StartupRepository
from app.schemas.startup import StartupCreate, StartupListResponse, StartupResponse, StartupUpdate
from app.utils.exceptions import ForbiddenError, NotFoundError


class StartupService:
    """Startup CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = StartupRepository(session)

    async def create(self, user_id: uuid.UUID, data: StartupCreate) -> StartupResponse:
        startup = await self.repo.create(user_id, data)
        return StartupResponse.model_validate(startup)

    async def get(self, user_id: uuid.UUID, startup_id: uuid.UUID) -> StartupResponse:
        startup = await self.repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")
        return StartupResponse.model_validate(startup)

    async def list(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10,
        search: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> StartupListResponse:
        items, total = await self.repo.list_for_user(user_id, page, page_size, search, industry)
        return StartupListResponse(
            items=[StartupResponse.model_validate(s) for s in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update(
        self, user_id: uuid.UUID, startup_id: uuid.UUID, data: StartupUpdate
    ) -> StartupResponse:
        startup = await self.repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")
        updated = await self.repo.update(startup, data)
        return StartupResponse.model_validate(updated)

    async def delete(self, user_id: uuid.UUID, startup_id: uuid.UUID) -> None:
        startup = await self.repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")
        await self.repo.delete(startup)

    async def get_model(self, user_id: uuid.UUID, startup_id: uuid.UUID):
        """Return ORM model for internal service use."""
        startup = await self.repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")
        return startup
