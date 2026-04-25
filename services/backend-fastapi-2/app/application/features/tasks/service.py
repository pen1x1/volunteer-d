from dataclasses import dataclass
from datetime import datetime

from app.application.common.exceptions import NotFoundError, ValidationError
from app.domain.workflows import ensure_task_transition
from app.enums.statuses import TaskStatus
from app.infrastructure.tasks import SqlAlchemyTaskRepository
from app.models.tasks import Task


@dataclass(frozen=True)
class ActingUser:
    user_id: int
    role: str
    org_id: int | None


class TaskService:
    def __init__(self, repo: SqlAlchemyTaskRepository) -> None:
        self._repo = repo

    async def list_all(
        self,
        *,
        status: str | None = None,
        org_id: int | None = None,
        assigned_user_id: int | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Task], int]:
        return await self._repo.list_all(
            status=status,
            org_id=org_id,
            assigned_user_id=assigned_user_id,
            limit=limit,
            offset=offset,
        )

    async def get_by_id(self, task_id: int) -> Task:
        task = await self._repo.get_by_id(task_id)
        if task is None:
            raise NotFoundError(f"Задача {task_id} не найдена")
        return task

    async def accept(
        self,
        task_id: int,
        *,
        actor: ActingUser,
        accepting_org_id: int,
        deadline: datetime | None,
    ) -> Task:
        task = await self.get_by_id(task_id)
        ensure_task_transition(task.status, TaskStatus.ACCEPTED.value)
        self._authorize_org(actor, accepting_org_id)
        if deadline is not None and deadline <= datetime.utcnow():
            raise ValidationError("Дедлайн должен быть в будущем")
        if deadline is not None:
            await self._repo.set_deadline(task, deadline=deadline)
        return await self._repo.accept(
            task,
            accepted_by_org_id=accepting_org_id,
            accepted_by_user_id=actor.user_id,
        )

    async def assign_volunteers(
        self,
        task_id: int,
        *,
        actor: ActingUser,
        user_ids: list[int],
    ) -> Task:
        task = await self.get_by_id(task_id)
        self._authorize_for_task(actor, task, allow_volunteer=False)
        if not user_ids:
            raise ValidationError("Список волонтёров не может быть пустым")
        return await self._repo.assign_volunteers(task, user_ids=user_ids)

    async def update_status(
        self,
        task_id: int,
        *,
        actor: ActingUser,
        status: str,
    ) -> Task:
        task = await self.get_by_id(task_id)
        ensure_task_transition(task.status, status)
        self._authorize_for_task(actor, task, allow_volunteer=True)
        return await self._repo.update_status(task, status=status)

    @staticmethod
    def _authorize_org(actor: ActingUser, target_org_id: int) -> None:
        if actor.role == "admin":
            return
        if actor.org_id is None or actor.org_id != target_org_id:
            raise ValidationError(
                "Нельзя выполнять действие от лица чужой организации"
            )

    @staticmethod
    def _authorize_for_task(
        actor: ActingUser,
        task: Task,
        *,
        allow_volunteer: bool,
    ) -> None:
        if actor.role == "admin":
            return

        if actor.role in {"moderator", "organization"}:
            if actor.org_id is None:
                raise ValidationError("У пользователя не задана организация")
            allowed_orgs = {task.org_id}
            if task.accepted_by_org_id is not None:
                allowed_orgs.add(task.accepted_by_org_id)
            if actor.org_id not in allowed_orgs:
                raise ValidationError("Задача относится к другой организации")
            return

        if allow_volunteer and actor.role == "volunteer":
            assigned_ids = {tv.user_id for tv in task.volunteers}
            if actor.user_id not in assigned_ids:
                raise ValidationError("Вы не назначены на эту задачу")
            return

        raise ValidationError("Недостаточно прав для этого действия")
