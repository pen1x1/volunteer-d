from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.auth import Role, User
from app.models.complaints import Complaint
from app.models.organizations import Organization
from app.models.tasks import Task


class SqlAlchemyUserAdminRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_users(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[User], int]:
        items_result = await self._session.execute(
            select(User)
            .options(selectinload(User.role_rel))
            .order_by(User.id)
            .limit(limit)
            .offset(offset)
        )
        total = await self._session.scalar(select(func.count()).select_from(User)) or 0
        return list(items_result.scalars().all()), int(total)

    async def get_user_by_id(self, user_id: int) -> User | None:
        result = await self._session.execute(
            select(User).options(selectinload(User.role_rel)).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_role_by_name(self, role_name: str) -> Role | None:
        result = await self._session.execute(
            select(Role).where(Role.name == role_name)
        )
        return result.scalar_one_or_none()

    async def update_user(
        self,
        user: User,
        *,
        full_name: str | None,
        role_id: int | None,
        org_id: int | None,
    ) -> User:
        if full_name is not None:
            user.full_name = full_name
        if role_id is not None:
            user.role = role_id
        user.org_id = org_id
        await self._session.flush()
        await self._session.refresh(user, ["role_rel"])
        return user

    async def set_password(self, user: User, *, password_hash: str) -> None:
        user.password_hash = password_hash
        await self._session.flush()

    async def get_stats(self) -> dict[str, int]:
        users_count = await self._session.scalar(select(func.count()).select_from(User))
        orgs_count = await self._session.scalar(select(func.count()).select_from(Organization))
        complaints_count = await self._session.scalar(select(func.count()).select_from(Complaint))
        tasks_count = await self._session.scalar(select(func.count()).select_from(Task))
        volunteers_count = await self._session.scalar(
            select(func.count()).select_from(User).join(Role, User.role == Role.id).where(Role.name == "volunteer")
        )
        moderators_count = await self._session.scalar(
            select(func.count()).select_from(User).join(Role, User.role == Role.id).where(Role.name == "moderator")
        )
        admins_count = await self._session.scalar(
            select(func.count()).select_from(User).join(Role, User.role == Role.id).where(Role.name == "admin")
        )

        complaints_new = await self._session.scalar(
            select(func.count()).select_from(Complaint).where(Complaint.status == "new")
        )
        complaints_in_review = await self._session.scalar(
            select(func.count()).select_from(Complaint).where(Complaint.status == "in_review")
        )
        complaints_approved = await self._session.scalar(
            select(func.count()).select_from(Complaint).where(Complaint.status == "approved")
        )
        complaints_rejected = await self._session.scalar(
            select(func.count()).select_from(Complaint).where(Complaint.status == "rejected")
        )
        complaints_converted_to_task = await self._session.scalar(
            select(func.count()).select_from(Complaint).where(Complaint.status == "converted_to_task")
        )

        tasks_new = await self._session.scalar(
            select(func.count()).select_from(Task).where(Task.status == "new")
        )
        tasks_accepted = await self._session.scalar(
            select(func.count()).select_from(Task).where(Task.status == "accepted")
        )
        tasks_in_progress = await self._session.scalar(
            select(func.count()).select_from(Task).where(Task.status == "in_progress")
        )
        tasks_done = await self._session.scalar(
            select(func.count()).select_from(Task).where(Task.status == "done")
        )
        tasks_cancelled = await self._session.scalar(
            select(func.count()).select_from(Task).where(Task.status == "cancelled")
        )

        org_active = await self._session.scalar(
            select(func.count()).select_from(Organization).where(Organization.subscription_status == "active")
        )
        org_inactive = await self._session.scalar(
            select(func.count()).select_from(Organization).where(Organization.subscription_status == "inactive")
        )
        org_expired = await self._session.scalar(
            select(func.count()).select_from(Organization).where(Organization.subscription_status == "expired")
        )
        return {
            "users": users_count or 0,
            "organizations": orgs_count or 0,
            "complaints": complaints_count or 0,
            "tasks": tasks_count or 0,
            "volunteers": volunteers_count or 0,
            "moderators": moderators_count or 0,
            "admins": admins_count or 0,
            "complaints_new": complaints_new or 0,
            "complaints_in_review": complaints_in_review or 0,
            "complaints_approved": complaints_approved or 0,
            "complaints_rejected": complaints_rejected or 0,
            "complaints_converted_to_task": complaints_converted_to_task or 0,
            "tasks_new": tasks_new or 0,
            "tasks_accepted": tasks_accepted or 0,
            "tasks_in_progress": tasks_in_progress or 0,
            "tasks_done": tasks_done or 0,
            "tasks_cancelled": tasks_cancelled or 0,
            "organizations_subscription_active": org_active or 0,
            "organizations_subscription_inactive": org_inactive or 0,
            "organizations_subscription_expired": org_expired or 0,
        }
