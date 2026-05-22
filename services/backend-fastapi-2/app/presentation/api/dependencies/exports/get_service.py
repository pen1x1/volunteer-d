from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.admin import AdminService
from app.application.features.complaints import ComplaintService
from app.application.features.exports import ExportService
from app.application.features.tasks import TaskService
from app.infrastructure.admin import SqlAlchemyUserAdminRepository
from app.infrastructure.complaints import SqlAlchemyComplaintRepository
from app.infrastructure.map_objects import SqlAlchemyMapObjectRepository
from app.infrastructure.organizations import SqlAlchemyOrganizationRepository
from app.infrastructure.tasks import SqlAlchemyTaskRepository
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def get_export_service(session: AsyncSession = Depends(get_db_session)) -> ExportService:
    return ExportService(
        admin_service=AdminService(SqlAlchemyUserAdminRepository(session)),
        complaint_service=ComplaintService(
            complaints=SqlAlchemyComplaintRepository(session),
            map_objects=SqlAlchemyMapObjectRepository(session),
            tasks=SqlAlchemyTaskRepository(session),
            organizations=SqlAlchemyOrganizationRepository(session),
        ),
        task_service=TaskService(SqlAlchemyTaskRepository(session)),
    )
