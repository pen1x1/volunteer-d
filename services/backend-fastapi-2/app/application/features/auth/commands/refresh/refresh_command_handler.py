from app.application.common.exceptions import AuthenticationError
from app.application.common.interfaces import RefreshTokenRepository, UserQueryRepository
from app.application.features.auth.commands.refresh.refresh_command import RefreshTokenCommand
from app.application.features.auth.models.token_pair import TokenPair
from app.application.features.auth.models.user_view import UserView
from app.application.features.auth.token_pair_factory import TokenPairFactory
from app.auth.security import hash_refresh_token


class RefreshTokenCommandHandler:
    def __init__(
        self,
        *,
        refresh_tokens: RefreshTokenRepository,
        users: UserQueryRepository,
        token_pair_factory: TokenPairFactory,
    ) -> None:
        self._refresh_tokens = refresh_tokens
        self._users = users
        self._token_pair_factory = token_pair_factory

    async def handle(self, command: RefreshTokenCommand) -> TokenPair:
        if not command.refresh_token:
            raise AuthenticationError("Не передан refresh_token")

        token_hash = hash_refresh_token(command.refresh_token)
        stored = await self._refresh_tokens.get_active_by_hash(token_hash)
        if stored is None:
            raise AuthenticationError("Refresh-токен недействителен или истёк")

        user = await self._users.get_by_id(stored.user_id)
        if user is None:
            raise AuthenticationError("Пользователь не найден")

        await self._refresh_tokens.revoke(stored)

        return await self._token_pair_factory.issue(
            user=UserView(
                id=user.id,
                email=user.email,
                role=user.role_name,
                org_id=user.org_id,
                full_name=user.full_name,
            ),
        )
