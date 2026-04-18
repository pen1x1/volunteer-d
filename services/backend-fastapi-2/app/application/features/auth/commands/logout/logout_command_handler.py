from app.application.common.interfaces import RefreshTokenRepository
from app.application.features.auth.commands.logout.logout_command import LogoutCommand
from app.auth.security import hash_refresh_token


class LogoutCommandHandler:
    def __init__(self, *, refresh_tokens: RefreshTokenRepository) -> None:
        self._refresh_tokens = refresh_tokens

    async def handle(self, command: LogoutCommand) -> None:
        if not command.refresh_token:
            return
        await self._refresh_tokens.revoke_by_hash(hash_refresh_token(command.refresh_token))
