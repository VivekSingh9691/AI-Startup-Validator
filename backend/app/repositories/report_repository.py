"""Report data access layer."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report


class ReportRepository:
    """Repository for Report CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, report_id: uuid.UUID) -> Optional[Report]:
        result = await self.session.execute(select(Report).where(Report.id == report_id))
        return result.scalar_one_or_none()

    async def get_by_id_for_startup(self, report_id: uuid.UUID, startup_id: uuid.UUID) -> Optional[Report]:
        result = await self.session.execute(
            select(Report).where(Report.id == report_id, Report.startup_id == startup_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10,
        search: Optional[str] = None,
        startup_id: Optional[uuid.UUID] = None,
    ) -> tuple[list[Report], int]:
        from app.models import Startup

        query = (
            select(Report)
            .join(Startup, Report.startup_id == Startup.id)
            .where(Startup.user_id == user_id)
        )

        if search:
            query = query.where(Report.title.ilike(f"%{search}%"))
        if startup_id:
            query = query.where(Report.startup_id == startup_id)

        count_query = select(func.count()).select_from(query.subquery())
        total = await self.session.scalar(count_query) or 0

        query = query.order_by(Report.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.session.execute(query)
        return list(result.scalars().all()), total

    async def create(self, report: Report) -> Report:
        self.session.add(report)
        await self.session.flush()
        await self.session.refresh(report)
        return report

    async def count_for_user(self, user_id: uuid.UUID) -> int:
        from app.models import Startup

        result = await self.session.scalar(
            select(func.count())
            .select_from(Report)
            .join(Startup, Report.startup_id == Startup.id)
            .where(Startup.user_id == user_id)
        )
        return result or 0

    async def delete(self, report: Report) -> None:
        await self.session.delete(report)
