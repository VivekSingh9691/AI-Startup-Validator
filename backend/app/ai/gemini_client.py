"""Google Gemini API client using the latest google-genai SDK."""

import asyncio
import json
import re
from typing import Any

from google import genai
from google.genai import types

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class GeminiClient:
    """Wrapper around the Google GenAI SDK with JSON response parsing."""

    def __init__(self) -> None:
        self.model_name = settings.gemini_model
        self._client: genai.Client | None = None
        if settings.gemini_api_key:
            self._client = genai.Client(api_key=settings.gemini_api_key)

    def is_configured(self) -> bool:
        return self._client is not None

    async def generate_json(self, prompt: str) -> dict[str, Any]:
        """Generate structured JSON from Gemini asynchronously."""
        if not self.is_configured():
            return self._fallback_response(prompt)

        try:
            response = await asyncio.to_thread(self._generate_sync, prompt)
            text = response.text or "{}"
            return self._parse_json(text)
        except Exception as exc:
            logger.error("Gemini API error: %s", exc)
            return self._fallback_response(prompt)

    def _generate_sync(self, prompt: str):
        """Sync SDK call executed in a thread pool."""
        assert self._client is not None
        return self._client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                top_p=0.95,
                max_output_tokens=8192,
                response_mime_type="application/json",
            ),
        )

    def _parse_json(self, text: str) -> dict[str, Any]:
        """Parse JSON from model response, handling edge cases."""
        text = text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\n?", "", text)
            text = re.sub(r"\n?```$", "", text)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                return json.loads(match.group())
            raise

    def _fallback_response(self, prompt: str) -> dict[str, Any]:
        """Deterministic fallback when API key is missing or API fails."""
        return {
            "title": "Analysis Preview",
            "summary": (
                "Configure GEMINI_API_KEY in your environment to receive full AI-powered analysis. "
                "This is a structured preview based on your startup data."
            ),
            "score": 65,
            "content": {
                "note": "Set GEMINI_API_KEY in backend/.env for live AI analysis.",
                "preview": prompt[:500],
                "recommendations": [
                    "Validate your problem statement with 10+ customer interviews",
                    "Define clear success metrics for your MVP",
                    "Research top 5 competitors in your industry",
                    "Build a financial model with 12-month projections",
                ],
            },
        }
