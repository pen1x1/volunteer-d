from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse

from app.application.common.exceptions import ValidationError
from app.application.features.billing import BillingService
from app.core import settings
from app.presentation.api.contracts.billing import (
    CheckoutRequest,
    CheckoutResponse,
    SubscriptionResponse,
)
from app.presentation.api.dependencies.auth.require_role import (
    get_current_user_token,
    require_role,
)
from app.presentation.api.dependencies.billing import get_billing_service

router = APIRouter(prefix="/billing", tags=["billing"])


@router.post(
    "/checkout",
    response_model=CheckoutResponse,
    summary="Создать платеж ЮKassa для подписки",
    dependencies=[Depends(require_role("moderator", "admin"))],
)
async def create_checkout(
    payload: CheckoutRequest,
    token=Depends(get_current_user_token),
    service: BillingService = Depends(get_billing_service),
) -> CheckoutResponse:
    org_id = payload.org_id or token.org_id
    if org_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="org_id is required for checkout",
        )
    result = await service.create_checkout(org_id=org_id, user_id=int(token.subject))
    return CheckoutResponse(payment_id=result.payment_id, confirmation_url=result.confirmation_url)


@router.get(
    "/subscription/me",
    response_model=SubscriptionResponse,
    summary="Текущий статус подписки организации",
    dependencies=[Depends(require_role("moderator", "admin"))],
)
async def get_subscription(
    org_id: int | None = None,
    token=Depends(get_current_user_token),
    service: BillingService = Depends(get_billing_service),
) -> SubscriptionResponse:
    target_org_id = org_id or token.org_id
    if target_org_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="org_id is required",
        )
    snapshot = await service.get_subscription(target_org_id)
    return SubscriptionResponse(
        org_id=snapshot.org_id,
        status=snapshot.status,
        expires_at=snapshot.expires_at,
    )


@router.post(
    "/webhooks/yookassa",
    summary="Webhook для событий ЮKassa",
    include_in_schema=False,
)
async def yookassa_webhook(
    request: Request,
    service: BillingService = Depends(get_billing_service),
) -> JSONResponse:
    webhook_secret = settings.YOOKASSA_WEBHOOK_SECRET.strip()
    if webhook_secret:
        incoming_secret = request.headers.get("X-Yookassa-Webhook-Secret", "")
        if incoming_secret != webhook_secret:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook secret")

    payload = await request.json()
    try:
        await service.process_webhook(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return JSONResponse({"status": "ok"})
