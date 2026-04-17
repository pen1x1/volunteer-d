from __future__ import annotations

from datetime import datetime
from typing import Protocol

from app.models.auth import RefreshToken


class RefreshTokenRepository(Protocol):
    async def create(self, *, user_id: int, token_hash: str, expires_at: datetime) -> RefreshToken: ...

    async def get_active_by_hash(self, token_hash: str) -> RefreshToken | None: ...

    async def revoke(self, token: RefreshToken) -> None: ...

    async def revoke_by_hash(self, token_hash: str) -> bool: ...

    async def revoke_all_for_user(self, user_id: int) -> None: ...
