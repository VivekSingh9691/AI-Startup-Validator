"""AI analysis orchestration service."""

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.gemini_client import GeminiClient
from app.ai.prompts import ANALYSIS_TITLES, build_prompt
from app.models.analysis import AnalysisType
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.startup_repository import StartupRepository
from app.schemas.analysis import AnalysisResponse, RunAllAnalysesResponse
from app.utils.exceptions import NotFoundError


ALL_ANALYSIS_TYPES = [t.value for t in AnalysisType]


class AIService:
    """Runs AI analysis modules and persists results."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.startup_repo = StartupRepository(session)
        self.analysis_repo = AnalysisRepository(session)
        self.gemini = GeminiClient()

    def _startup_to_dict(self, startup) -> dict[str, Any]:
        return {
            "name": startup.name,
            "industry": startup.industry,
            "target_audience": startup.target_audience,
            "problem_statement": startup.problem_statement,
            "solution": startup.solution,
            "revenue_model": startup.revenue_model,
            "funding_stage": startup.funding_stage,
            "team_size": startup.team_size,
        }

    async def run_analysis(
        self, user_id: uuid.UUID, startup_id: uuid.UUID, analysis_type: str
    ) -> AnalysisResponse:
        startup = await self.startup_repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")

        prompt = build_prompt(analysis_type, self._startup_to_dict(startup))
        result = await self.gemini.generate_json(prompt)

        title = result.get("title") or ANALYSIS_TITLES.get(analysis_type, analysis_type)
        summary = result.get("summary")
        content = result.get("content", result)
        score = result.get("score")

        analysis = await self.analysis_repo.upsert_analysis(
            startup_id=startup_id,
            analysis_type=analysis_type,
            title=title,
            summary=summary,
            content=content if isinstance(content, dict) else {"data": content},
            score=int(score) if score is not None else None,
            model_used=self.gemini.model_name if self.gemini.is_configured() else "fallback",
        )

        if analysis_type == AnalysisType.INVESTOR_READINESS.value and score is not None:
            startup.investor_readiness_score = int(score)
            await self.session.flush()

        return AnalysisResponse.model_validate(analysis)

    async def run_all_analyses(self, user_id: uuid.UUID, startup_id: uuid.UUID) -> RunAllAnalysesResponse:
        analyses: list[AnalysisResponse] = []
        investor_score = None

        for analysis_type in ALL_ANALYSIS_TYPES:
            result = await self.run_analysis(user_id, startup_id, analysis_type)
            analyses.append(result)
            if analysis_type == AnalysisType.INVESTOR_READINESS.value:
                investor_score = result.score

        startup = await self.startup_repo.get_by_id_for_user(startup_id, user_id)
        if startup and investor_score is not None:
            startup.status = "analyzed"
            await self.session.flush()

        return RunAllAnalysesResponse(
            startup_id=startup_id,
            analyses=analyses,
            investor_readiness_score=investor_score,
        )

    async def list_analyses(self, user_id: uuid.UUID, startup_id: uuid.UUID) -> list[AnalysisResponse]:
        startup = await self.startup_repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")
        analyses = await self.analysis_repo.list_for_startup(startup_id)
        return [AnalysisResponse.model_validate(a) for a in analyses]

    async def get_analysis(
        self, user_id: uuid.UUID, startup_id: uuid.UUID, analysis_id: uuid.UUID
    ) -> AnalysisResponse:
        startup = await self.startup_repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")
        analysis = await self.analysis_repo.get_by_id(analysis_id)
        if analysis is None or analysis.startup_id != startup_id:
            raise NotFoundError("Analysis")
        return AnalysisResponse.model_validate(analysis)
