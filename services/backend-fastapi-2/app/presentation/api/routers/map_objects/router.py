from fastapi import APIRouter, Depends, HTTPException, status

from app.application.common.exceptions import NotFoundError, ValidationError
from app.application.features.map_objects import MapObjectService
from app.presentation.api.contracts.map_objects import MapObjectRequest, MapObjectResponse
from app.presentation.api.dependencies.map_objects import get_map_object_service
from app.presentation.api.dependencies.auth.require_role import require_role

router = APIRouter(prefix="/objects", tags=["objects"])


@router.get(
    "",
    response_model=list[MapObjectResponse],
    summary="Список объектов на карте",
    description="Возвращает все объекты карты (парки, дворы, дороги и т.д.). Доступно всем.",
)
async def list_objects(
    service: MapObjectService = Depends(get_map_object_service),
) -> list[MapObjectResponse]:
    objs = await service.list_all()
    return [MapObjectResponse.model_validate(o) for o in objs]


@router.get(
    "/{obj_id}",
    response_model=MapObjectResponse,
    summary="Объект карты по ID",
    description="Возвращает данные конкретного объекта карты.",
)
async def get_object(
    obj_id: int,
    service: MapObjectService = Depends(get_map_object_service),
) -> MapObjectResponse:
    try:
        obj = await service.get_by_id(obj_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return MapObjectResponse.model_validate(obj)


@router.post(
    "",
    response_model=MapObjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать объект карты",
    description="Добавляет новый объект на карту. Только для администратора или модератора.",
    dependencies=[Depends(require_role("admin", "moderator"))],
)
async def create_object(
    payload: MapObjectRequest,
    service: MapObjectService = Depends(get_map_object_service),
) -> MapObjectResponse:
    try:
        obj = await service.create(
            name=payload.name,
            address=payload.address,
            lat=payload.lat,
            lng=payload.lng,
            object_type=payload.object_type,
            external_id=payload.external_id,
            source=payload.source,
        )
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return MapObjectResponse.model_validate(obj)


@router.put(
    "/{obj_id}",
    response_model=MapObjectResponse,
    summary="Обновить объект карты",
    description="Изменяет данные объекта карты. Только для администратора или модератора.",
    dependencies=[Depends(require_role("admin", "moderator"))],
)
async def update_object(
    obj_id: int,
    payload: MapObjectRequest,
    service: MapObjectService = Depends(get_map_object_service),
) -> MapObjectResponse:
    try:
        obj = await service.update(
            obj_id,
            name=payload.name,
            address=payload.address,
            lat=payload.lat,
            lng=payload.lng,
            object_type=payload.object_type,
            external_id=payload.external_id,
            source=payload.source,
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return MapObjectResponse.model_validate(obj)


@router.delete(
    "/{obj_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить объект карты",
    description="Удаляет объект карты по ID. Только для администратора или модератора.",
    dependencies=[Depends(require_role("admin", "moderator"))],
)
async def delete_object(
    obj_id: int,
    service: MapObjectService = Depends(get_map_object_service),
) -> None:
    try:
        await service.delete(obj_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
