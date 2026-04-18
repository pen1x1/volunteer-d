from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.application.common.interfaces import UserQueryRepository
from app.application.features.auth.models import StoredUser
from app.domain.auth import AuthUser
from app.models.auth import User


class SqlAlchemyUserQueryRepository(UserQueryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: int) -> AuthUser | None:
        result = await self._session.execute(
            select(User).options(selectinload(User.role_rel)).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if user is None:
            return None
        return AuthUser(
            id=user.id,
            email=user.email,
            role_name=user.role_rel.name,
            org_id=user.org_id,
            full_name=user.full_name,
        )

    async def get_stored_by_email(self, email: str) -> StoredUser | None:
        result = await self._session.execute(
            select(User).options(selectinload(User.role_rel)).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        if user is None:
            return None
        return StoredUser(
            id=user.id,
            email=user.email,
            role=user.role_rel.name,
            org_id=user.org_id,
            password_hash=user.password_hash,
            full_name=user.full_name,
        )
