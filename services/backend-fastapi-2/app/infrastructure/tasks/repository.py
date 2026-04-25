from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.tasks import Task, TaskVolunteer


class SqlAlchemyTaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(
        self,
        *,
        status: str | None = None,
        org_id: int | None = None,
        assigned_user_id: int | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Task], int]:
        filters = []
        if status is not None:
            filters.append(Task.status == status)
        if org_id is not None:
            filters.append(Task.org_id == org_id)
        if assigned_user_id is not None:
            filters.append(
                Task.id.in_(
                    select(TaskVolunteer.task_id).where(
                        TaskVolunteer.user_id == assigned_user_id
                    )
                )
            )

        base = (
            select(Task)
            .options(selectinload(Task.volunteers))
            .order_by(Task.created_at.desc())
        )
        count_query = select(func.count()).select_from(Task)
        for f in filters:
            base = base.where(f)
            count_query = count_query.where(f)

        items_result = await self._session.execute(base.limit(limit).offset(offset))
        total = await self._session.scalar(count_query) or 0
        return list(items_result.scalars().all()), int(total)

    async def get_by_id(self, task_id: int) -> Task | None:
        result = await self._session.execute(
            select(Task)
            .options(
                selectinload(Task.volunteers).selectinload(TaskVolunteer.user),
                selectinload(Task.complaint),
                selectinload(Task.organization),
            )
            .where(Task.id == task_id)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        *,
        complaint_id: int,
        org_id: int,
        title: str,
    ) -> Task:
        task = Task(complaint_id=complaint_id, org_id=org_id, title=title)
        self._session.add(task)
        await self._session.flush()
        await self._session.refresh(task)
        return task

    async def accept(
        self,
        task: Task,
        *,
        accepted_by_org_id: int,
        accepted_by_user_id: int,
    ) -> Task:
        task.accepted_by_org_id = accepted_by_org_id
        task.accepted_by_user_id = accepted_by_user_id
        task.accepted_at = datetime.utcnow()
        task.status = "accepted"
        await self._session.flush()
        await self._session.refresh(task)
        return task

    async def set_deadline(self, task: Task, *, deadline: datetime | None) -> Task:
        task.deadline = deadline
        await self._session.flush()
        await self._session.refresh(task)
        return task

    async def assign_volunteers(self, task: Task, *, user_ids: list[int]) -> Task:
        await self._session.execute(
            delete(TaskVolunteer).where(TaskVolunteer.task_id == task.id)
        )
        for uid in user_ids:
            self._session.add(TaskVolunteer(task_id=task.id, user_id=uid))
        await self._session.flush()
        refreshed = await self.get_by_id(task.id)
        return refreshed  # type: ignore[return-value]

    async def update_status(self, task: Task, *, status: str) -> Task:
        task.status = status
        await self._session.flush()
        await self._session.refresh(task)
        return task
