from app.application.common.exceptions import ValidationError
from app.application.common.interfaces import PasswordHasher, RoleRepository, UserCommandRepository
from app.application.features.auth.commands.register.register_command import RegisterCommand
from app.application.features.auth.models.token_pair import TokenPair
from app.application.features.auth.models.user_view import UserView
from app.application.features.auth.token_pair_factory import TokenPairFactory


class RegisterCommandHandler:
    def __init__(
        self,
        *,
        users: UserCommandRepository,
        roles: RoleRepository,
        hasher: PasswordHasher,
        token_pair_factory: TokenPairFactory,
    ) -> None:
        self._users = users
        self._roles = roles
        self._hasher = hasher
        self._token_pair_factory = token_pair_factory

    async def handle(self, command: RegisterCommand) -> TokenPair:
        email = command.email.strip().lower()
        role_name = command.role_name.strip().lower()

        if "@" not in email:
            raise ValidationError("Некорректный email")

        existing = await self._users.get_by_email(email)
        if existing is not None:
            raise ValidationError("Такой email уже зарегистрирован")

        role_id = await self._roles.get_id_by_name(role_name)
        if role_id is None:
            raise ValidationError("Неизвестная роль")

        user = await self._users.create(
            email=email,
            password_hash=self._hasher.hash(command.password),
            role_id=role_id,
            org_id=command.org_id,
        )
        return await self._token_pair_factory.issue(
            user=UserView(
                id=user.id,
                email=user.email,
                role=user.role_name,
                org_id=user.org_id,
                full_name=user.full_name,
            ),
        )
