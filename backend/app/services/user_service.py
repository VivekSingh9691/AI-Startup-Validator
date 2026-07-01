"""User profile business logic."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.authentication import hash_password, verify_password
from app.repositories.report_repository import ReportRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import ChangePasswordRequest
from app.schemas.user import UserProfileResponse, UserResponse, UserUpdate
from app.utils.exceptions import UnauthorizedError


class UserService:
    """User profile and settings operations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.report_repo = ReportRepository(session)

    async def get_profile(self, user_id: uuid.UUID) -> UserProfileResponse:
        user = await self.user_repo.get_by_id(user_id)
        startup_count, _ = await self.user_repo.get_profile_stats(user_id)
        report_count = await self.report_repo.count_for_user(user_id)
        return UserProfileResponse(
            **UserResponse.model_validate(user).model_dump(),
            startup_count=startup_count,
            report_count=report_count,
        )

    async def update_profile(self, user_id: uuid.UUID, data: UserUpdate) -> UserResponse:
        user = await self.user_repo.get_by_id(user_id)
        updated = await self.user_repo.update(user, data)
        return UserResponse.model_validate(updated)

    async def change_password(self, user_id: uuid.UUID, data: ChangePasswordRequest) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user.hashed_password:
            raise UnauthorizedError("Password login is not enabled for this account")
        if not verify_password(data.current_password, user.hashed_password):
            raise UnauthorizedError("Current password is incorrect")
        await self.user_repo.update_password(user, hash_password(data.new_password))
