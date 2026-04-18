from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.application.common.interfaces import RefreshTokenRepository, TokenService
from app.application.features.auth.models.token_pair import TokenPair
from app.application.features.auth.models.user_view import UserView
from app.auth.security import generate_refresh_token, hash_refresh_token
from app.core import settings


class TokenPairFactory:
    def __init__(
        self,
        *,
        tokens: TokenService,
        refresh_tokens: RefreshTokenRepository,
    ) -> None:
        self._tokens = tokens
        self._refresh_tokens = refresh_tokens

    async def issue(self, *, user: UserView) -> TokenPair:
        access_token = self._tokens.create_access_token(
            subject=str(user.id), role=user.role, org_id=user.org_id
        )
        refresh_token = generate_refresh_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
        await self._refresh_tokens.create(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=expires_at,
        )
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=user,
        )
