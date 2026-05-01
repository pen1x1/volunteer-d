from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.admin import AdminService
from app.infrastructure.admin import SqlAlchemyUserAdminRepository
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def get_admin_service(session: AsyncSession = Depends(get_db_session)) -> AdminService:
    return AdminService(SqlAlchemyUserAdminRepository(session))
