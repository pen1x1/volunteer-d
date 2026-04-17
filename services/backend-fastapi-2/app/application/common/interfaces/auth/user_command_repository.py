from typing import Protocol

from app.domain.auth import AuthUser


class UserCommandRepository(Protocol):
    async def get_by_email(self, email: str) -> AuthUser | None: ...

    async def create(self, *, email: str, password_hash: str, role_id: int, org_id: int | None) -> AuthUser: ...
