"""Analysis data access layer."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis import Analysis


class AnalysisRepository:
    """Repository for Analysis CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, analysis_id: uuid.UUID) -> Optional[Analysis]:
        result = await self.session.execute(select(Analysis).where(Analysis.id == analysis_id))
        return result.scalar_one_or_none()

    async def list_for_startup(self, startup_id: uuid.UUID) -> list[Analysis]:
        result = await self.session.execute(
            select(Analysis)
            .where(Analysis.startup_id == startup_id)
            .order_by(Analysis.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_type(self, startup_id: uuid.UUID, analysis_type: str) -> Optional[Analysis]:
        result = await self.session.execute(
            select(Analysis).where(
                Analysis.startup_id == startup_id,
                Analysis.analysis_type == analysis_type,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, analysis: Analysis) -> Analysis:
        self.session.add(analysis)
        await self.session.flush()
        await self.session.refresh(analysis)
        return analysis

    async def upsert_analysis(
        self,
        startup_id: uuid.UUID,
        analysis_type: str,
        title: str,
        content: dict,
        summary: Optional[str] = None,
        score: Optional[int] = None,
        model_used: Optional[str] = None,
    ) -> Analysis:
        existing = await self.get_by_type(startup_id, analysis_type)
        if existing:
            existing.title = title
            existing.summary = summary
            existing.content = content
            existing.score = score
            existing.model_used = model_used
            await self.session.flush()
            await self.session.refresh(existing)
            return existing

        analysis = Analysis(
            startup_id=startup_id,
            analysis_type=analysis_type,
            title=title,
            summary=summary,
            content=content,
            score=score,
            model_used=model_used,
        )
        return await self.create(analysis)

    async def count_for_user_startups(self, user_id: uuid.UUID) -> int:
        from app.models import Startup

        result = await self.session.scalar(
            select(func.count())
            .select_from(Analysis)
            .join(Startup, Analysis.startup_id == Startup.id)
            .where(Startup.user_id == user_id)
        )
        return result or 0

    async def get_type_counts(self, user_id: uuid.UUID) -> dict[str, int]:
        from app.models import Startup

        result = await self.session.execute(
            select(Analysis.analysis_type, func.count())
            .join(Startup, Analysis.startup_id == Startup.id)
            .where(Startup.user_id == user_id)
            .group_by(Analysis.analysis_type)
        )
        return {row[0]: row[1] for row in result.all()}
