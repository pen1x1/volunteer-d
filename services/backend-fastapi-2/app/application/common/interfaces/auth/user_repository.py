from typing import Protocol

from app.application.common.interfaces.auth.user_command_repository import UserCommandRepository
from app.application.common.interfaces.auth.user_query_repository import UserQueryRepository


class UserRepository(UserCommandRepository, UserQueryRepository, Protocol):
    pass
