from fastapi import APIRouter, Depends, status

from app.application.features.admin import AdminService
from app.models.auth import User
from app.presentation.api.contracts.admin import (
    ResetPasswordRequest,
    StatsResponse,
    UserAdminResponse,
    UserAdminUpdate,
)
from app.presentation.api.contracts.common import PageParams, PageResponse, page_params
from app.presentation.api.dependencies.admin import get_admin_service
from app.presentation.api.dependencies.auth.require_role import require_role

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_role("admin"))],
)


def _to_user_response(user: User) -> UserAdminResponse:
    return UserAdminResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role_id=user.role,
        role_name=user.role_rel.name,
        org_id=user.org_id,
        created_at=user.created_at,
    )


@router.get(
    "/users",
    response_model=PageResponse[UserAdminResponse],
    summary="Список всех пользователей",
    description="Возвращает страницу зарегистрированных пользователей. Только для администратора.",
)
async def list_users(
    page: PageParams = Depends(page_params),
    service: AdminService = Depends(get_admin_service),
) -> PageResponse[UserAdminResponse]:
    users, total = await service.list_users(limit=page.limit, offset=page.offset)
    return PageResponse[UserAdminResponse](
        items=[_to_user_response(u) for u in users],
        total=total,
        limit=page.limit,
        offset=page.offset,
    )


@router.put(
    "/users/{user_id}",
    response_model=UserAdminResponse,
    summary="Редактировать пользователя",
    description=(
        "Изменяет данные пользователя: имя, роль, организацию. "
        "Только для администратора."
    ),
)
async def update_user(
    user_id: int,
    payload: UserAdminUpdate,
    service: AdminService = Depends(get_admin_service),
) -> UserAdminResponse:
    user = await service.update_user(
        user_id,
        full_name=payload.full_name,
        role_name=payload.role_name,
        org_id=payload.org_id,
    )
    return _to_user_response(user)


@router.post(
    "/users/{user_id}/reset-password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Сбросить пароль пользователя",
    description="Устанавливает новый пароль для указанного пользователя. Только для администратора.",
)
async def reset_password(
    user_id: int,
    payload: ResetPasswordRequest,
    service: AdminService = Depends(get_admin_service),
) -> None:
    await service.reset_password(user_id, new_password=payload.new_password)


@router.get(
    "/stats",
    response_model=StatsResponse,
    summary="Статистика платформы",
    description=(
        "Возвращает общую статистику: количество пользователей, организаций, "
        "жалоб и задач в системе. Только для администратора."
    ),
)
async def get_stats(
    service: AdminService = Depends(get_admin_service),
) -> StatsResponse:
    stats = await service.get_stats()
    return StatsResponse(**stats)
