"""Gemini client unit tests."""

import pytest

from app.ai.gemini_client import GeminiClient


@pytest.mark.asyncio
async def test_fallback_when_not_configured():
    client = GeminiClient()
    client._client = None
    assert client.is_configured() is False
    result = await client.generate_json("Analyze this startup")
    assert result["title"] == "Analysis Preview"
    assert "content" in result
    assert result["score"] == 65


@pytest.mark.asyncio
async def test_parse_json_with_code_fence():
    client = GeminiClient()
    parsed = client._parse_json('```json\n{"title": "Test", "score": 80}\n```')
    assert parsed["title"] == "Test"
    assert parsed["score"] == 80
