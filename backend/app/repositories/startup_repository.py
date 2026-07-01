"""Startup data access layer."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Startup
from app.schemas.startup import StartupCreate, StartupUpdate


class StartupRepository:
    """Repository for Startup CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, startup_id: uuid.UUID) -> Optional[Startup]:
        result = await self.session.execute(select(Startup).where(Startup.id == startup_id))
        return result.scalar_one_or_none()

    async def get_by_id_for_user(self, startup_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Startup]:
        result = await self.session.execute(
            select(Startup).where(Startup.id == startup_id, Startup.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10,
        search: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> tuple[list[Startup], int]:
        query = select(Startup).where(Startup.user_id == user_id)

        if search:
            query = query.where(Startup.name.ilike(f"%{search}%"))
        if industry:
            query = query.where(Startup.industry.ilike(f"%{industry}%"))

        count_query = select(func.count()).select_from(query.subquery())
        total = await self.session.scalar(count_query) or 0

        query = query.order_by(Startup.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.session.execute(query)
        return list(result.scalars().all()), total

    async def create(self, user_id: uuid.UUID, data: StartupCreate) -> Startup:
        startup = Startup(
            user_id=user_id,
            name=data.name,
            industry=data.industry,
            target_audience=data.target_audience,
            problem_statement=data.problem_statement,
            solution=data.solution,
            revenue_model=data.revenue_model,
            funding_stage=data.funding_stage.value,
            team_size=data.team_size,
            status="submitted",
        )
        self.session.add(startup)
        await self.session.flush()
        await self.session.refresh(startup)
        return startup

    async def update(self, startup: Startup, data: StartupUpdate) -> Startup:
        update_data = data.model_dump(exclude_unset=True)
        if "funding_stage" in update_data and update_data["funding_stage"] is not None:
            update_data["funding_stage"] = update_data["funding_stage"].value
        for field, value in update_data.items():
            setattr(startup, field, value)
        await self.session.flush()
        await self.session.refresh(startup)
        return startup

    async def delete(self, startup: Startup) -> None:
        await self.session.delete(startup)

    async def count_by_user(self, user_id: uuid.UUID) -> int:
        return await self.session.scalar(
            select(func.count()).select_from(Startup).where(Startup.user_id == user_id)
        ) or 0

    async def get_industry_counts(self, user_id: uuid.UUID) -> dict[str, int]:
        result = await self.session.execute(
            select(Startup.industry, func.count())
            .where(Startup.user_id == user_id)
            .group_by(Startup.industry)
        )
        return {row[0]: row[1] for row in result.all()}
