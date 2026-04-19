from app.application.common.exceptions import NotFoundError, ValidationError
from app.domain.workflows import ensure_complaint_transition
from app.enums.statuses import ComplaintStatus
from app.infrastructure.complaints import SqlAlchemyComplaintRepository
from app.infrastructure.map_objects import SqlAlchemyMapObjectRepository
from app.infrastructure.organizations import SqlAlchemyOrganizationRepository
from app.infrastructure.tasks import SqlAlchemyTaskRepository
from app.models.complaints import Complaint


class ComplaintService:
    def __init__(
        self,
        complaints: SqlAlchemyComplaintRepository,
        map_objects: SqlAlchemyMapObjectRepository,
        tasks: SqlAlchemyTaskRepository,
        organizations: SqlAlchemyOrganizationRepository,
    ) -> None:
        self._complaints = complaints
        self._map_objects = map_objects
        self._tasks = tasks
        self._organizations = organizations

    async def list_all(
        self,
        *,
        status: str | None = None,
        object_id: int | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Complaint], int]:
        return await self._complaints.list_all(
            status=status, object_id=object_id, limit=limit, offset=offset
        )

    async def create(
        self,
        *,
        object_id: int,
        user_id: int | None,
        text: str,
        is_anonymous: bool,
    ) -> Complaint:
        obj = await self._map_objects.get_by_id(object_id)
        if obj is None:
            raise NotFoundError(f"Объект карты {object_id} не найден")

        return await self._complaints.create(
            object_id=object_id,
            user_id=user_id,
            text=text,
            is_anonymous=is_anonymous,
        )

    async def update_status(self, complaint_id: int, *, status: str) -> Complaint:
        complaint = await self._complaints.get_by_id(complaint_id)
        if complaint is None:
            raise NotFoundError(f"Жалоба {complaint_id} не найдена")
        ensure_complaint_transition(complaint.status, status)
        return await self._complaints.update_status(complaint, status=status)

    async def moderate(
        self,
        complaint_id: int,
        *,
        decision: str,
        org_id: int | None = None,
    ) -> Complaint:
        """Одобрить или отклонить жалобу. При одобрении — создать задачу.

        decision: 'approved' | 'rejected'
        org_id: куда отправить задачу (если жалоба одобрена). Если None —
        возьмём первую доступную организацию для совместимости.
        """
        if decision not in {ComplaintStatus.APPROVED.value, ComplaintStatus.REJECTED.value}:
            raise ValidationError(
                "decision должен быть 'approved' или 'rejected'"
            )

        complaint = await self._complaints.get_by_id(complaint_id)
        if complaint is None:
            raise NotFoundError(f"Жалоба {complaint_id} не найдена")

        ensure_complaint_transition(complaint.status, decision)
        complaint = await self._complaints.update_status(complaint, status=decision)

        if decision == ComplaintStatus.REJECTED.value:
            return complaint

        target_org_id = org_id
        if target_org_id is None:
            orgs = await self._organizations.list_all()
            target_org_id = orgs[0].id if orgs else None
        if target_org_id is None:
            raise ValidationError(
                "Невозможно создать задачу: в системе нет ни одной организации"
            )

        title = f"Жалоба #{complaint.id}: {complaint.text[:80]}"
        await self._tasks.create(
            complaint_id=complaint.id,
            org_id=target_org_id,
            title=title,
        )
        complaint = await self._complaints.update_status(
            complaint, status=ComplaintStatus.CONVERTED_TO_TASK.value
        )
        return complaint
