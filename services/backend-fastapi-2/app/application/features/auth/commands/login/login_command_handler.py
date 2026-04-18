from app.application.common.exceptions import AuthenticationError
from app.application.common.interfaces import PasswordHasher, UserQueryRepository
from app.application.features.auth.commands.login.login_command import LoginCommand
from app.application.features.auth.models.token_pair import TokenPair
from app.application.features.auth.models.user_view import UserView
from app.application.features.auth.token_pair_factory import TokenPairFactory


class LoginCommandHandler:
    def __init__(
        self,
        *,
        users: UserQueryRepository,
        hasher: PasswordHasher,
        token_pair_factory: TokenPairFactory,
    ) -> None:
        self._users = users
        self._hasher = hasher
        self._token_pair_factory = token_pair_factory

    async def handle(self, command: LoginCommand) -> TokenPair:
        email = command.email.strip().lower()
        user = await self._users.get_stored_by_email(email)
        if user is None or not self._hasher.verify(command.password, user.password_hash):
            raise AuthenticationError("Неверный email или пароль")

        return await self._token_pair_factory.issue(
            user=UserView(
                id=user.id,
                email=user.email,
                role=user.role,
                org_id=user.org_id,
                full_name=getattr(user, "full_name", None),
            ),
        )
