from fastapi import APIRouter, Depends, Query

from app.application.features.tasks import ActingUser, TaskService
from app.enums.statuses import TaskStatus
from app.presentation.api.contracts.common import PageParams, PageResponse, page_params
from app.presentation.api.contracts.tasks import (
    AssignVolunteersRequest,
    TaskAcceptRequest,
    TaskDetailResponse,
    TaskResponse,
    TaskStatusUpdate,
)
from app.presentation.api.contracts.tasks.schemas import VolunteerInfo
from app.presentation.api.dependencies.auth.require_role import (
    get_current_user_token,
    require_role,
)
from app.presentation.api.dependencies.tasks import get_task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])

_ALLOWED_FILTER_STATUSES = {s.value for s in TaskStatus}


def _actor(token) -> ActingUser:
    return ActingUser(
        user_id=int(token.subject),
        role=token.role,
        org_id=token.org_id,
    )


@router.get(
    "",
    response_model=PageResponse[TaskResponse],
    summary="Список задач",
    description=(
        "Возвращает страницу задач с фильтрами по статусу и организации. "
        "Поддерживает пагинацию через `limit` и `offset`."
    ),
)
async def list_tasks(
    status: str | None = Query(None, description="Фильтр по статусу задачи"),
    org_id: int | None = Query(None, ge=1, description="Фильтр по ID организации"),
    page: PageParams = Depends(page_params),
    token=Depends(get_current_user_token),
    service: TaskService = Depends(get_task_service),
) -> PageResponse[TaskResponse]:
    if status is not None and status not in _ALLOWED_FILTER_STATUSES:
        from app.application.common.exceptions import ValidationError

        raise ValidationError(
            f"Недопустимый статус '{status}'. Доступно: {sorted(_ALLOWED_FILTER_STATUSES)}"
        )
    assigned_user_id = int(token.subject) if token.role == "volunteer" else None
    items, total = await service.list_all(
        status=status,
        org_id=org_id,
        assigned_user_id=assigned_user_id,
        limit=page.limit,
        offset=page.offset,
    )
    return PageResponse[TaskResponse](
        items=[TaskResponse.model_validate(t) for t in items],
        total=total,
        limit=page.limit,
        offset=page.offset,
    )


@router.get(
    "/{task_id}",
    response_model=TaskDetailResponse,
    summary="Задача по ID",
    description="Возвращает детальную информацию о задаче, включая список назначенных волонтёров.",
)
async def get_task(
    task_id: int,
    token=Depends(get_current_user_token),
    service: TaskService = Depends(get_task_service),
) -> TaskDetailResponse:
    task = await service.get_by_id(task_id)
    if token.role == "volunteer":
        TaskService._authorize_for_task(_actor(token), task, allow_volunteer=True)
    volunteers = [
        VolunteerInfo(
            user_id=tv.user_id,
            full_name=tv.user.full_name if tv.user else None,
            email=tv.user.email if tv.user else None,
            assigned_at=tv.assigned_at,
        )
        for tv in task.volunteers
    ]
    return TaskDetailResponse(
        **TaskResponse.model_validate(task).model_dump(),
        volunteers=volunteers,
    )


@router.put(
    "/{task_id}/accept",
    response_model=TaskResponse,
    summary="Принять задачу",
    description=(
        "Организация принимает задачу в работу. Требуется роль модератора или администратора. "
        "Модератор может принимать задачи только своей организации."
    ),
)
async def accept_task(
    task_id: int,
    payload: TaskAcceptRequest,
    token=Depends(get_current_user_token),
    _role: str = Depends(require_role("moderator", "admin")),
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    task = await service.accept(
        task_id,
        actor=_actor(token),
        accepting_org_id=payload.org_id,
        deadline=payload.deadline,
    )
    return TaskResponse.model_validate(task)


@router.put(
    "/{task_id}/assign",
    response_model=TaskDetailResponse,
    summary="Назначить волонтёров",
    description=(
        "Назначает список волонтёров на задачу. Существующие назначения заменяются новыми. "
        "Доступно модератору задачи или администратору."
    ),
)
async def assign_volunteers(
    task_id: int,
    payload: AssignVolunteersRequest,
    token=Depends(get_current_user_token),
    _role: str = Depends(require_role("moderator", "admin")),
    service: TaskService = Depends(get_task_service),
) -> TaskDetailResponse:
    task = await service.assign_volunteers(
        task_id,
        actor=_actor(token),
        user_ids=payload.user_ids,
    )
    volunteers = [
        VolunteerInfo(
            user_id=tv.user_id,
            full_name=tv.user.full_name if tv.user else None,
            email=tv.user.email if tv.user else None,
            assigned_at=tv.assigned_at,
        )
        for tv in task.volunteers
    ]
    return TaskDetailResponse(
        **TaskResponse.model_validate(task).model_dump(),
        volunteers=volunteers,
    )


@router.put(
    "/{task_id}/status",
    response_model=TaskResponse,
    summary="Обновить статус задачи",
    description=(
        "Изменяет статус задачи согласно правилам state-machine. "
        "Волонтёр может менять статус только своих задач, модератор — задач своей организации."
    ),
)
async def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    token=Depends(get_current_user_token),
    _role: str = Depends(require_role("volunteer", "moderator", "admin")),
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    task = await service.update_status(
        task_id,
        actor=_actor(token),
        status=payload.status,
    )
    return TaskResponse.model_validate(task)
