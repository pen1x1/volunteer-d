from app.application.common.exceptions import NotFoundError, ValidationError
from app.auth.security import hash_password
from app.infrastructure.admin import SqlAlchemyUserAdminRepository
from app.models.auth import User


class AdminService:
    def __init__(self, repo: SqlAlchemyUserAdminRepository) -> None:
        self._repo = repo

    async def list_users(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[User], int]:
        return await self._repo.list_users(limit=limit, offset=offset)

    async def get_user(self, user_id: int) -> User:
        user = await self._repo.get_user_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        return user

    async def update_user(
        self,
        user_id: int,
        *,
        full_name: str | None,
        role_name: str | None,
        org_id: int | None,
    ) -> User:
        user = await self.get_user(user_id)

        role_id: int | None = None
        if role_name is not None:
            role = await self._repo.get_role_by_name(role_name)
            if role is None:
                raise ValidationError(f"Unknown role: {role_name}")
            role_id = role.id

        return await self._repo.update_user(user, full_name=full_name, role_id=role_id, org_id=org_id)

    async def reset_password(self, user_id: int, *, new_password: str) -> None:
        user = await self.get_user(user_id)
        pw_hash = hash_password(new_password)
        await self._repo.set_password(user, password_hash=pw_hash)

    async def get_stats(self) -> dict[str, int]:
        return await self._repo.get_stats()
