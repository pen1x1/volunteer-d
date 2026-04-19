from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.complaints import ComplaintService
from app.infrastructure.complaints import SqlAlchemyComplaintRepository
from app.infrastructure.map_objects import SqlAlchemyMapObjectRepository
from app.infrastructure.organizations import SqlAlchemyOrganizationRepository
from app.infrastructure.tasks import SqlAlchemyTaskRepository
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def get_complaint_service(session: AsyncSession = Depends(get_db_session)) -> ComplaintService:
    return ComplaintService(
        complaints=SqlAlchemyComplaintRepository(session),
        map_objects=SqlAlchemyMapObjectRepository(session),
        tasks=SqlAlchemyTaskRepository(session),
        organizations=SqlAlchemyOrganizationRepository(session),
    )
