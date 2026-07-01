"""Google OAuth token verification."""

import httpx

from app.config import get_settings
from app.utils.exceptions import UnauthorizedError
from app.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class GoogleOAuthService:
    """Verify Google ID tokens from the frontend Sign-In flow."""

    GOOGLE_TOKEN_INFO = "https://oauth2.googleapis.com/tokeninfo"

    async def verify_id_token(self, id_token: str) -> dict:
        """Validate ID token and return Google user claims."""
        if not settings.google_client_id:
            raise UnauthorizedError("Google OAuth is not configured on the server")

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                self.GOOGLE_TOKEN_INFO,
                params={"id_token": id_token},
            )

        if response.status_code != 200:
            logger.warning("Google token verification failed: %s", response.text)
            raise UnauthorizedError("Invalid Google token")

        payload = response.json()

        if payload.get("aud") != settings.google_client_id:
            raise UnauthorizedError("Google token audience mismatch")

        if payload.get("email_verified") not in ("true", True):
            raise UnauthorizedError("Google email is not verified")

        return {
            "google_id": payload["sub"],
            "email": payload["email"].lower(),
            "full_name": payload.get("name") or payload["email"].split("@")[0],
            "avatar_url": payload.get("picture"),
        }
