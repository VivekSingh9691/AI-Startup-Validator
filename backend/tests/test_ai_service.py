"""AI service tests with mocked Gemini client."""

import uuid
from unittest.mock import AsyncMock, patch

import pytest

from app.services.ai_service import AIService


@pytest.mark.asyncio
async def test_run_analysis_returns_response(monkeypatch):
    mock_session = AsyncMock()
    service = AIService(mock_session)

    startup_id = uuid.uuid4()
    user_id = uuid.uuid4()

    class FakeStartup:
        id = startup_id
        name = "TestCo"
        industry = "SaaS"
        target_audience = "Developers"
        problem_statement = "Problem" * 3
        solution = "Solution" * 3
        revenue_model = "Subscription"
        funding_stage = "seed"
        team_size = 3
        investor_readiness_score = None

    async def fake_get(*args, **kwargs):
        return FakeStartup()

    async def fake_upsert(**kwargs):
        sid = startup_id

        class Analysis:
            id = uuid.uuid4()
            startup_id = sid
            analysis_type = kwargs["analysis_type"]
            title = kwargs["title"]
            summary = kwargs.get("summary")
            content = kwargs["content"]
            score = kwargs.get("score")
            model_used = kwargs.get("model_used")
            created_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)

        return Analysis()

    service.startup_repo.get_by_id_for_user = fake_get
    service.analysis_repo.upsert_analysis = fake_upsert
    service.gemini.generate_json = AsyncMock(
        return_value={
            "title": "SWOT Analysis",
            "summary": "Strong opportunity",
            "score": 72,
            "content": {"strengths": ["Team"]},
        }
    )

    result = await service.run_analysis(user_id, startup_id, "swot_analysis")
    assert result.analysis_type == "swot_analysis"
    assert result.score == 72
