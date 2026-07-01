"""Authentication business logic."""

import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication import (
    create_access_token,
    create_refresh_token,
    get_subject_from_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.authentication.jwt_handler import TokenValidationError
from app.config import get_settings
from app.repositories.email_verification_repository import EmailVerificationRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    GoogleAuthRequest,
    TokenResponse,
    UserLogin,
    UserRegister,
    VerifyEmailRequest,
)
from app.schemas.user import UserCreate
from app.services.email_service import EmailService
from app.services.oauth_service import GoogleOAuthService
from app.utils.exceptions import ConflictError, NotFoundError, UnauthorizedError
from app.utils.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class AuthService:
    """Handles registration, login, logout, verification, and OAuth."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.token_repo = RefreshTokenRepository(session)
        self.verification_repo = EmailVerificationRepository(session)
        self.email_service = EmailService()
        self.google_oauth = GoogleOAuthService()

    async def register(self, data: UserRegister) -> TokenResponse:
        existing = await self.user_repo.get_by_email(data.email)
        if existing:
            raise ConflictError("Email already registered")

        user = await self.user_repo.create(
            UserCreate(email=data.email, password=data.password, full_name=data.full_name),
            hash_password(data.password),
            is_verified=settings.skip_email_verification,
        )
        if not settings.skip_email_verification:
            await self._send_verification_email(user)
        return await self._issue_tokens(user.id)

    async def login(self, data: UserLogin) -> TokenResponse:
        user = await self.user_repo.get_by_email(data.email)
        if user is None or not user.hashed_password:
            raise UnauthorizedError("Invalid email or password")
        if not verify_password(data.password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedError("Account is inactive")
        return await self._issue_tokens(user.id)

    async def google_login(self, data: GoogleAuthRequest) -> TokenResponse:
        if not settings.google_oauth_configured:
            raise UnauthorizedError(
                "Google Sign-In is not configured. Set GOOGLE_CLIENT_ID or use email/password."
            )
        claims = await self.google_oauth.verify_id_token(data.id_token)
        user = await self.user_repo.get_by_google_id(claims["google_id"])

        if user is None:
            existing = await self.user_repo.get_by_email(claims["email"])
            if existing:
                existing.google_id = claims["google_id"]
                existing.auth_provider = "google"
                existing.is_verified = True
                if claims.get("avatar_url"):
                    existing.avatar_url = claims["avatar_url"]
                user = existing
                await self.session.flush()
            else:
                user = await self.user_repo.create(
                    UserCreate(
                        email=claims["email"],
                        password=secrets.token_urlsafe(32),
                        full_name=claims["full_name"],
                    ),
                    hashed_password=None,
                    auth_provider="google",
                    google_id=claims["google_id"],
                    is_verified=True,
                    avatar_url=claims.get("avatar_url"),
                )

        if not user.is_active:
            raise UnauthorizedError("Account is inactive")

        return await self._issue_tokens(user.id)

    async def verify_email(self, data: VerifyEmailRequest) -> dict:
        token_hash = hash_refresh_token(data.token)
        stored = await self.verification_repo.get_by_hash(token_hash)
        if stored is None or self.verification_repo.is_expired(stored):
            raise UnauthorizedError("Invalid or expired verification token")

        user = await self.user_repo.get_by_id(stored.user_id)
        if user is None:
            raise NotFoundError("User")

        await self.user_repo.mark_verified(user)
        await self.session.delete(stored)
        return {"message": "Email verified successfully"}

    async def resend_verification(self, user_id: uuid.UUID) -> dict:
        user = await self.user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError("User")
        if user.is_verified:
            return {"message": "Email is already verified"}

        await self._send_verification_email(user)
        return {"message": "Verification email sent"}

    async def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            user_id = get_subject_from_token(refresh_token, "refresh")
        except TokenValidationError as exc:
            raise UnauthorizedError("Invalid refresh token") from exc

        token_hash = hash_refresh_token(refresh_token)
        stored = await self.token_repo.get_by_hash(token_hash)
        if stored is None:
            raise UnauthorizedError("Refresh token not found or revoked")
        if stored.expires_at < datetime.now(timezone.utc):
            raise UnauthorizedError("Refresh token expired")

        await self.token_repo.revoke(stored)
        return await self._issue_tokens(user_id)

    async def logout(self, refresh_token: str) -> None:
        token_hash = hash_refresh_token(refresh_token)
        stored = await self.token_repo.get_by_hash(token_hash)
        if stored:
            await self.token_repo.revoke(stored)

    async def logout_all(self, user_id) -> None:
        await self.token_repo.revoke_all_for_user(user_id)

    async def _send_verification_email(self, user) -> None:
        await self.verification_repo.delete_for_user(user.id)
        raw_token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(
            hours=settings.email_verification_expire_hours
        )
        await self.verification_repo.create(
            user.id,
            hash_refresh_token(raw_token),
            expires_at,
        )
        verify_url = f"{settings.frontend_url}/verify-email?token={raw_token}"
        sent = await self.email_service.send_verification_email(
            user.email, user.full_name, verify_url
        )
        if settings.debug and not sent:
            logger.info("Dev verification URL for %s: %s", user.email, verify_url)

    async def _issue_tokens(self, user_id) -> TokenResponse:
        access_token = create_access_token(user_id)
        refresh_token, expires_at = create_refresh_token(user_id)
        await self.token_repo.create(user_id, hash_refresh_token(refresh_token), expires_at)
        return TokenResponse(access_token=access_token, refresh_token=refresh_token)
