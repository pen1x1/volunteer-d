from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.application.common.interfaces import UserCommandRepository
from app.domain.auth import AuthUser
from app.models.auth import User


class SqlAlchemyUserCommandRepository(UserCommandRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(self, email: str) -> AuthUser | None:
        result = await self._session.execute(
            select(User).options(selectinload(User.role_rel)).where(User.email == email)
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

    async def create(self, *, email: str, password_hash: str, role_id: int, org_id: int | None) -> AuthUser:
        user = User(
            email=email,
            password_hash=password_hash,
            role=role_id,
            org_id=org_id,
        )
        self._session.add(user)
        await self._session.flush()
        result = await self._session.execute(
            select(User).options(selectinload(User.role_rel)).where(User.id == user.id)
        )
        persisted_user = result.scalar_one()
        return AuthUser(
            id=persisted_user.id,
            email=persisted_user.email,
            role_name=persisted_user.role_rel.name,
            org_id=persisted_user.org_id,
            full_name=persisted_user.full_name,
        )
