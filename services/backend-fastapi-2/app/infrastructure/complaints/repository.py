from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.complaints import Complaint


class SqlAlchemyComplaintRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(
        self,
        *,
        status: str | None = None,
        object_id: int | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Complaint], int]:
        filters = []
        if status is not None:
            filters.append(Complaint.status == status)
        if object_id is not None:
            filters.append(Complaint.object_id == object_id)

        base = select(Complaint).order_by(Complaint.created_at.desc())
        count_query = select(func.count()).select_from(Complaint)
        for f in filters:
            base = base.where(f)
            count_query = count_query.where(f)

        items_result = await self._session.execute(base.limit(limit).offset(offset))
        total = await self._session.scalar(count_query) or 0
        return list(items_result.scalars().all()), int(total)

    async def get_by_id(self, complaint_id: int) -> Complaint | None:
        result = await self._session.execute(
            select(Complaint).where(Complaint.id == complaint_id)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        *,
        object_id: int,
        user_id: int | None,
        text: str,
        is_anonymous: bool,
    ) -> Complaint:
        complaint = Complaint(
            object_id=object_id,
            user_id=user_id,
            text=text,
            is_anonymous=is_anonymous,
        )
        self._session.add(complaint)
        await self._session.flush()
        await self._session.refresh(complaint)
        return complaint

    async def update_status(self, complaint: Complaint, *, status: str) -> Complaint:
        complaint.status = status
        await self._session.flush()
        await self._session.refresh(complaint)
        return complaint
