from app.application.common.exceptions import NotFoundError, ValidationError
from app.infrastructure.map_objects import SqlAlchemyMapObjectRepository
from app.models.map_objects import MapObject

_VALID_SOURCES = {"manual", "yandex", "2gis"}


class MapObjectService:
    def __init__(self, repo: SqlAlchemyMapObjectRepository) -> None:
        self._repo = repo

    async def list_all(self) -> list[MapObject]:
        return await self._repo.list_all()

    async def get_by_id(self, obj_id: int) -> MapObject:
        obj = await self._repo.get_by_id(obj_id)
        if obj is None:
            raise NotFoundError(f"MapObject {obj_id} not found")
        return obj

    async def create(
        self,
        *,
        name: str,
        address: str | None,
        lat: float | None,
        lng: float | None,
        object_type: str | None,
        external_id: str | None,
        source: str,
    ) -> MapObject:
        if source not in _VALID_SOURCES:
            raise ValidationError(f"Invalid source. Allowed: {_VALID_SOURCES}")
        return await self._repo.create(
            name=name,
            address=address,
            lat=lat,
            lng=lng,
            object_type=object_type,
            external_id=external_id,
            source=source,
        )

    async def update(
        self,
        obj_id: int,
        *,
        name: str,
        address: str | None,
        lat: float | None,
        lng: float | None,
        object_type: str | None,
        external_id: str | None,
        source: str,
    ) -> MapObject:
        if source not in _VALID_SOURCES:
            raise ValidationError(f"Invalid source. Allowed: {_VALID_SOURCES}")
        obj = await self.get_by_id(obj_id)
        return await self._repo.update(
            obj,
            name=name,
            address=address,
            lat=lat,
            lng=lng,
            object_type=object_type,
            external_id=external_id,
            source=source,
        )

    async def delete(self, obj_id: int) -> None:
        obj = await self.get_by_id(obj_id)
        await self._repo.delete(obj)
