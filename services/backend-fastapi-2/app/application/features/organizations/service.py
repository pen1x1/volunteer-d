from app.application.common.exceptions import NotFoundError
from app.infrastructure.organizations import SqlAlchemyOrganizationRepository
from app.models.organizations import Organization


class OrganizationService:
    def __init__(self, repo: SqlAlchemyOrganizationRepository) -> None:
        self._repo = repo

    async def list_all(self) -> list[Organization]:
        return await self._repo.list_all()

    async def get_by_id(self, org_id: int) -> Organization:
        org = await self._repo.get_by_id(org_id)
        if org is None:
            raise NotFoundError(f"Organization {org_id} not found")
        return org

    async def create(self, *, name: str, description: str | None, contact: str | None) -> Organization:
        return await self._repo.create(name=name, description=description, contact=contact)

    async def update(
        self,
        org_id: int,
        *,
        name: str,
        description: str | None,
        contact: str | None,
    ) -> Organization:
        org = await self.get_by_id(org_id)
        return await self._repo.update(org, name=name, description=description, contact=contact)

    async def delete(self, org_id: int) -> None:
        org = await self.get_by_id(org_id)
        await self._repo.delete(org)
