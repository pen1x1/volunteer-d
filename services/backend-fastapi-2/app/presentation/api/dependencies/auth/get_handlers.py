from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.auth import (
    GetCurrentUserQueryHandler,
    LoginCommandHandler,
    LogoutCommandHandler,
    RefreshTokenCommandHandler,
    RegisterCommandHandler,
    TokenPairFactory,
)
from app.infrastructure.auth.persistence import (
    SqlAlchemyRefreshTokenRepository,
    SqlAlchemyRoleRepository,
    SqlAlchemyUserCommandRepository,
    SqlAlchemyUserQueryRepository,
)
from app.infrastructure.auth.security import JwtTokenService, PBKDF2PasswordHasher
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def _token_pair_factory(session: AsyncSession) -> TokenPairFactory:
    return TokenPairFactory(
        tokens=JwtTokenService(),
        refresh_tokens=SqlAlchemyRefreshTokenRepository(session),
    )


def get_register_command_handler(
    session: AsyncSession = Depends(get_db_session),
) -> RegisterCommandHandler:
    return RegisterCommandHandler(
        users=SqlAlchemyUserCommandRepository(session),
        roles=SqlAlchemyRoleRepository(session),
        hasher=PBKDF2PasswordHasher(),
        token_pair_factory=_token_pair_factory(session),
    )


def get_login_command_handler(
    session: AsyncSession = Depends(get_db_session),
) -> LoginCommandHandler:
    return LoginCommandHandler(
        users=SqlAlchemyUserQueryRepository(session),
        hasher=PBKDF2PasswordHasher(),
        token_pair_factory=_token_pair_factory(session),
    )


def get_refresh_token_command_handler(
    session: AsyncSession = Depends(get_db_session),
) -> RefreshTokenCommandHandler:
    return RefreshTokenCommandHandler(
        refresh_tokens=SqlAlchemyRefreshTokenRepository(session),
        users=SqlAlchemyUserQueryRepository(session),
        token_pair_factory=_token_pair_factory(session),
    )


def get_logout_command_handler(
    session: AsyncSession = Depends(get_db_session),
) -> LogoutCommandHandler:
    return LogoutCommandHandler(refresh_tokens=SqlAlchemyRefreshTokenRepository(session))


def get_current_user_query_handler(
    session: AsyncSession = Depends(get_db_session),
) -> GetCurrentUserQueryHandler:
    return GetCurrentUserQueryHandler(users=SqlAlchemyUserQueryRepository(session))
