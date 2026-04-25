from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.organizations import Organization


class SqlAlchemyOrganizationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[Organization]:
        result = await self._session.execute(select(Organization).order_by(Organization.name))
        return list(result.scalars().all())

    async def get_by_id(self, org_id: int) -> Organization | None:
        result = await self._session.execute(select(Organization).where(Organization.id == org_id))
        return result.scalar_one_or_none()

    async def create(self, *, name: str, description: str | None, contact: str | None) -> Organization:
        org = Organization(name=name, description=description, contact=contact)
        self._session.add(org)
        await self._session.flush()
        await self._session.refresh(org)
        return org

    async def update(
        self,
        org: Organization,
        *,
        name: str,
        description: str | None,
        contact: str | None,
    ) -> Organization:
        org.name = name
        org.description = description
        org.contact = contact
        await self._session.flush()
        await self._session.refresh(org)
        return org

    async def delete(self, org: Organization) -> None:
        await self._session.delete(org)
        await self._session.flush()
