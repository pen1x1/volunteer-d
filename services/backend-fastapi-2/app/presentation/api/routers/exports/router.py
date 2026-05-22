from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from app.application.features.exports import ExportService
from app.presentation.api.dependencies.auth.require_active_subscription import (
    require_active_subscription,
)
from app.presentation.api.dependencies.auth.require_role import require_role
from app.presentation.api.dependencies.exports import get_export_service

router = APIRouter(prefix="/exports", tags=["exports"])


def _file_response(payload: bytes, filename: str, media_type: str) -> StreamingResponse:
    response = StreamingResponse(iter([payload]), media_type=media_type)
    response.headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@router.get(
    "/admin/stats.xlsx",
    dependencies=[Depends(require_role("admin"))],
)
async def export_admin_stats_xlsx(
    service: ExportService = Depends(get_export_service),
) -> StreamingResponse:
    data = await service.admin_stats_xlsx()
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return _file_response(
        data,
        f"admin-stats-{timestamp}.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@router.get(
    "/admin/stats.pdf",
    dependencies=[Depends(require_role("admin"))],
)
async def export_admin_stats_pdf(
    service: ExportService = Depends(get_export_service),
) -> StreamingResponse:
    data = await service.admin_stats_pdf()
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return _file_response(data, f"admin-stats-{timestamp}.pdf", "application/pdf")


@router.get(
    "/complaints.xlsx",
    dependencies=[
        Depends(require_role("moderator", "admin")),
        Depends(require_active_subscription),
    ],
)
async def export_complaints_xlsx(
    status: str | None = Query(default=None),
    service: ExportService = Depends(get_export_service),
) -> StreamingResponse:
    data = await service.complaints_xlsx(status=status)
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return _file_response(
        data,
        f"complaints-{timestamp}.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@router.get(
    "/complaints.pdf",
    dependencies=[
        Depends(require_role("moderator", "admin")),
        Depends(require_active_subscription),
    ],
)
async def export_complaints_pdf(
    status: str | None = Query(default=None),
    service: ExportService = Depends(get_export_service),
) -> StreamingResponse:
    data = await service.complaints_pdf(status=status)
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return _file_response(data, f"complaints-{timestamp}.pdf", "application/pdf")


@router.get(
    "/tasks.xlsx",
    dependencies=[
        Depends(require_role("moderator", "admin")),
        Depends(require_active_subscription),
    ],
)
async def export_tasks_xlsx(
    status: str | None = Query(default=None),
    service: ExportService = Depends(get_export_service),
) -> StreamingResponse:
    data = await service.tasks_xlsx(status=status)
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return _file_response(
        data,
        f"tasks-{timestamp}.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@router.get(
    "/tasks.pdf",
    dependencies=[
        Depends(require_role("moderator", "admin")),
        Depends(require_active_subscription),
    ],
)
async def export_tasks_pdf(
    status: str | None = Query(default=None),
    service: ExportService = Depends(get_export_service),
) -> StreamingResponse:
    data = await service.tasks_pdf(status=status)
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return _file_response(data, f"tasks-{timestamp}.pdf", "application/pdf")
