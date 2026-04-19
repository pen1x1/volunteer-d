from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.map_objects import MapObject


class SqlAlchemyMapObjectRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[MapObject]:
        result = await self._session.execute(select(MapObject).order_by(MapObject.name))
        return list(result.scalars().all())

    async def get_by_id(self, obj_id: int) -> MapObject | None:
        result = await self._session.execute(select(MapObject).where(MapObject.id == obj_id))
        return result.scalar_one_or_none()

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
        obj = MapObject(
            name=name,
            address=address,
            lat=lat,
            lng=lng,
            object_type=object_type,
            external_id=external_id,
            source=source,
        )
        self._session.add(obj)
        await self._session.flush()
        await self._session.refresh(obj)
        return obj

    async def update(
        self,
        obj: MapObject,
        *,
        name: str,
        address: str | None,
        lat: float | None,
        lng: float | None,
        object_type: str | None,
        external_id: str | None,
        source: str,
    ) -> MapObject:
        obj.name = name
        obj.address = address
        obj.lat = lat
        obj.lng = lng
        obj.object_type = object_type
        obj.external_id = external_id
        obj.source = source
        await self._session.flush()
        await self._session.refresh(obj)
        return obj

    async def delete(self, obj: MapObject) -> None:
        await self._session.delete(obj)
        await self._session.flush()
