from typing import Protocol

from app.application.features.auth.models.stored_user import StoredUser
from app.domain.auth import AuthUser


class UserQueryRepository(Protocol):
    async def get_by_id(self, user_id: int) -> AuthUser | None: ...

    async def get_stored_by_email(self, email: str) -> StoredUser | None: ...
