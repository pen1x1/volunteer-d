from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.tasks import TaskService
from app.infrastructure.tasks import SqlAlchemyTaskRepository
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def get_task_service(session: AsyncSession = Depends(get_db_session)) -> TaskService:
    return TaskService(SqlAlchemyTaskRepository(session))
