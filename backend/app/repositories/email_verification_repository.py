"""Email verification token repository."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.email_verification import EmailVerificationToken


class EmailVerificationRepository:
    """Persist and validate email verification tokens."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self, user_id: uuid.UUID, token_hash: str, expires_at: datetime
    ) -> EmailVerificationToken:
        token = EmailVerificationToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(token)
        await self.session.flush()
        return token

    async def get_by_hash(self, token_hash: str) -> Optional[EmailVerificationToken]:
        result = await self.session.execute(
            select(EmailVerificationToken).where(
                EmailVerificationToken.token_hash == token_hash
            )
        )
        return result.scalar_one_or_none()

    async def delete_for_user(self, user_id: uuid.UUID) -> None:
        result = await self.session.execute(
            select(EmailVerificationToken).where(EmailVerificationToken.user_id == user_id)
        )
        for token in result.scalars().all():
            await self.session.delete(token)

    def is_expired(self, token: EmailVerificationToken) -> bool:
        return token.expires_at < datetime.now(timezone.utc)
