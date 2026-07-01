"""Dashboard statistics business logic."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Startup
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.report_repository import ReportRepository
from app.repositories.startup_repository import StartupRepository
from app.schemas.dashboard import DashboardStats


class DashboardService:
    """Aggregated metrics for the user dashboard."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.startup_repo = StartupRepository(session)
        self.report_repo = ReportRepository(session)
        self.analysis_repo = AnalysisRepository(session)

    async def get_stats(self, user_id: uuid.UUID) -> DashboardStats:
        total_startups = await self.startup_repo.count_by_user(user_id)
        total_reports = await self.report_repo.count_for_user(user_id)
        total_analyses = await self.analysis_repo.count_for_user_startups(user_id)

        avg_score = await self.session.scalar(
            select(func.avg(Startup.investor_readiness_score)).where(
                Startup.user_id == user_id,
                Startup.investor_readiness_score.isnot(None),
            )
        )

        startups_by_industry = await self.startup_repo.get_industry_counts(user_id)
        analyses_by_type = await self.analysis_repo.get_type_counts(user_id)

        recent_result = await self.session.execute(
            select(Startup)
            .where(Startup.user_id == user_id)
            .order_by(Startup.created_at.desc())
            .limit(5)
        )
        recent_activity = [
            {
                "type": "startup",
                "id": str(s.id),
                "name": s.name,
                "status": s.status,
                "created_at": s.created_at.isoformat(),
            }
            for s in recent_result.scalars().all()
        ]

        return DashboardStats(
            total_startups=total_startups,
            total_reports=total_reports,
            total_analyses=total_analyses,
            average_investor_score=round(float(avg_score), 1) if avg_score else None,
            startups_by_industry=startups_by_industry,
            analyses_by_type=analyses_by_type,
            recent_activity=recent_activity,
        )
