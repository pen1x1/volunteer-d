from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.map_objects import MapObjectService
from app.infrastructure.map_objects import SqlAlchemyMapObjectRepository
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def get_map_object_service(session: AsyncSession = Depends(get_db_session)) -> MapObjectService:
    return MapObjectService(SqlAlchemyMapObjectRepository(session))
