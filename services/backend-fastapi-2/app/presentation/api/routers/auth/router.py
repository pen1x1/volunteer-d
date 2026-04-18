from fastapi import APIRouter, Depends, status

from app.application.features.auth import (
    GetCurrentUserQuery,
    GetCurrentUserQueryHandler,
    LoginCommand,
    LoginCommandHandler,
    LogoutCommand,
    LogoutCommandHandler,
    RefreshTokenCommand,
    RefreshTokenCommandHandler,
    RegisterCommand,
    RegisterCommandHandler,
)
from app.presentation.api.contracts.auth import (
    LoginRequest,
    LogoutRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.presentation.api.dependencies.auth import (
    get_current_user_id,
    get_current_user_query_handler,
    get_login_command_handler,
    get_logout_command_handler,
    get_refresh_token_command_handler,
    get_register_command_handler,
)
from app.presentation.api.routers.auth.map_responses import to_token_response, to_user_response

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=TokenResponse,
    summary="Регистрация нового пользователя",
    description="Создаёт учётную запись и возвращает пару access/refresh токенов.",
)
async def register(
    payload: RegisterRequest,
    handler: RegisterCommandHandler = Depends(get_register_command_handler),
) -> TokenResponse:
    result = await handler.handle(
        RegisterCommand(
            email=payload.email,
            password=payload.password,
            role_name=payload.role_name,
            org_id=payload.org_id,
        )
    )
    return to_token_response(result)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Вход в систему",
    description="Принимает email и пароль, возвращает access + refresh токены.",
)
async def login(
    payload: LoginRequest,
    handler: LoginCommandHandler = Depends(get_login_command_handler),
) -> TokenResponse:
    result = await handler.handle(LoginCommand(email=payload.email, password=payload.password))
    return to_token_response(result)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Обновление токена",
    description="Выдаёт новую пару access/refresh по действующему refresh-токену (с ротацией).",
)
async def refresh(
    payload: RefreshTokenRequest,
    handler: RefreshTokenCommandHandler = Depends(get_refresh_token_command_handler),
) -> TokenResponse:
    result = await handler.handle(RefreshTokenCommand(refresh_token=payload.refresh_token))
    return to_token_response(result)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Выход из системы",
    description="Инвалидирует переданный refresh-токен.",
)
async def logout(
    payload: LogoutRequest,
    handler: LogoutCommandHandler = Depends(get_logout_command_handler),
) -> None:
    await handler.handle(LogoutCommand(refresh_token=payload.refresh_token))


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Текущий пользователь",
    description="Возвращает данные авторизованного пользователя по access-токену.",
)
async def me(
    user_id: int = Depends(get_current_user_id),
    handler: GetCurrentUserQueryHandler = Depends(get_current_user_query_handler),
) -> UserResponse:
    result = await handler.handle(GetCurrentUserQuery(user_id=user_id))
    return to_user_response(result)
