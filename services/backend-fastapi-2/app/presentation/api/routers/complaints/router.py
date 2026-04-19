from fastapi import APIRouter, Depends, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.features.complaints import ComplaintService
from app.auth.security import decode_access_token
from app.enums.statuses import ComplaintStatus
from app.presentation.api.contracts.common import PageParams, PageResponse, page_params
from app.presentation.api.contracts.complaints import (
    ComplaintModerateRequest,
    ComplaintRequest,
    ComplaintResponse,
    ComplaintStatusUpdate,
)
from app.presentation.api.dependencies.auth.require_role import require_role
from app.presentation.api.dependencies.complaints import get_complaint_service

router = APIRouter(prefix="/complaints", tags=["complaints"])

_bearer = HTTPBearer(auto_error=False)

_ALLOWED_FILTER_STATUSES = {s.value for s in ComplaintStatus}


def _optional_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> int | None:
    if credentials is None:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        return int(payload.subject)
    except Exception:
        return None


@router.get(
    "",
    response_model=PageResponse[ComplaintResponse],
    summary="Список жалоб",
    description=(
        "Возвращает страницу жалоб с фильтрами по статусу и объекту. "
        "Поддерживает пагинацию через query-параметры `limit` и `offset`."
    ),
)
async def list_complaints(
    status: str | None = Query(None, description="Фильтр по статусу жалобы"),
    object_id: int | None = Query(None, ge=1, description="Фильтр по ID объекта карты"),
    page: PageParams = Depends(page_params),
    service: ComplaintService = Depends(get_complaint_service),
) -> PageResponse[ComplaintResponse]:
    if status is not None and status not in _ALLOWED_FILTER_STATUSES:
        from app.application.common.exceptions import ValidationError

        raise ValidationError(
            f"Недопустимый статус '{status}'. Доступно: {sorted(_ALLOWED_FILTER_STATUSES)}"
        )
    items, total = await service.list_all(
        status=status,
        object_id=object_id,
        limit=page.limit,
        offset=page.offset,
    )
    return PageResponse[ComplaintResponse](
        items=[ComplaintResponse.model_validate(c) for c in items],
        total=total,
        limit=page.limit,
        offset=page.offset,
    )


@router.post(
    "",
    response_model=ComplaintResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Подать жалобу",
    description=(
        "Создаёт жалобу на объект карты. Можно подать анонимно или от имени "
        "авторизованного пользователя. Жалоба попадает в очередь модерации."
    ),
)
async def create_complaint(
    payload: ComplaintRequest,
    user_id: int | None = Depends(_optional_user_id),
    service: ComplaintService = Depends(get_complaint_service),
) -> ComplaintResponse:
    complaint = await service.create(
        object_id=payload.object_id,
        user_id=None if payload.is_anonymous else user_id,
        text=payload.text,
        is_anonymous=payload.is_anonymous,
    )
    return ComplaintResponse.model_validate(complaint)


@router.put(
    "/{complaint_id}/status",
    response_model=ComplaintResponse,
    summary="Изменить статус жалобы",
    description=(
        "Прямое изменение статуса жалобы. Допустимые переходы определены state-machine. "
        "Только для модератора или администратора."
    ),
    dependencies=[Depends(require_role("moderator", "admin"))],
)
async def update_complaint_status(
    complaint_id: int,
    payload: ComplaintStatusUpdate,
    service: ComplaintService = Depends(get_complaint_service),
) -> ComplaintResponse:
    complaint = await service.update_status(complaint_id, status=payload.status)
    return ComplaintResponse.model_validate(complaint)


@router.post(
    "/{complaint_id}/moderate",
    response_model=ComplaintResponse,
    summary="Модерация жалобы",
    description=(
        "Принимает решение по жалобе: одобрить (approved) — будет создана задача "
        "для волонтёров, либо отклонить (rejected). Только для модератора/администратора."
    ),
    dependencies=[Depends(require_role("moderator", "admin"))],
)
async def moderate_complaint(
    complaint_id: int,
    payload: ComplaintModerateRequest,
    service: ComplaintService = Depends(get_complaint_service),
) -> ComplaintResponse:
    complaint = await service.moderate(
        complaint_id,
        decision=payload.decision,
        org_id=payload.org_id,
    )
    return ComplaintResponse.model_validate(complaint)
