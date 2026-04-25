from fastapi import APIRouter, Depends, HTTPException, status

from app.application.common.exceptions import NotFoundError
from app.application.features.organizations import OrganizationService
from app.presentation.api.contracts.organizations import OrgRequest, OrgResponse
from app.presentation.api.dependencies.organizations import get_organization_service
from app.presentation.api.dependencies.auth.require_role import require_role

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get(
    "",
    response_model=list[OrgResponse],
    summary="Список организаций",
    description="Возвращает все волонтёрские организации. Доступно всем.",
)
async def list_organizations(
    service: OrganizationService = Depends(get_organization_service),
) -> list[OrgResponse]:
    orgs = await service.list_all()
    return [OrgResponse.model_validate(o) for o in orgs]


@router.get(
    "/{org_id}",
    response_model=OrgResponse,
    summary="Организация по ID",
    description="Возвращает данные одной организации по её идентификатору.",
)
async def get_organization(
    org_id: int,
    service: OrganizationService = Depends(get_organization_service),
) -> OrgResponse:
    try:
        org = await service.get_by_id(org_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return OrgResponse.model_validate(org)


@router.post(
    "",
    response_model=OrgResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать организацию",
    description="Создаёт новую волонтёрскую организацию. Только для администратора.",
    dependencies=[Depends(require_role("admin"))],
)
async def create_organization(
    payload: OrgRequest,
    service: OrganizationService = Depends(get_organization_service),
) -> OrgResponse:
    org = await service.create(name=payload.name, description=payload.description, contact=payload.contact)
    return OrgResponse.model_validate(org)


@router.put(
    "/{org_id}",
    response_model=OrgResponse,
    summary="Обновить организацию",
    description="Изменяет данные организации. Только для администратора.",
    dependencies=[Depends(require_role("admin"))],
)
async def update_organization(
    org_id: int,
    payload: OrgRequest,
    service: OrganizationService = Depends(get_organization_service),
) -> OrgResponse:
    try:
        org = await service.update(org_id, name=payload.name, description=payload.description, contact=payload.contact)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return OrgResponse.model_validate(org)


@router.delete(
    "/{org_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить организацию",
    description="Удаляет организацию по ID. Только для администратора.",
    dependencies=[Depends(require_role("admin"))],
)
async def delete_organization(
    org_id: int,
    service: OrganizationService = Depends(get_organization_service),
) -> None:
    try:
        await service.delete(org_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
