from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.organizations import OrganizationService
from app.infrastructure.organizations import SqlAlchemyOrganizationRepository
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def get_organization_service(session: AsyncSession = Depends(get_db_session)) -> OrganizationService:
    return OrganizationService(SqlAlchemyOrganizationRepository(session))
