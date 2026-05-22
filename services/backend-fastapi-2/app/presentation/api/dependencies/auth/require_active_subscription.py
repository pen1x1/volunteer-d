from fastapi import Depends, HTTPException, status

from app.application.features.billing import BillingService
from app.presentation.api.dependencies.auth.require_role import get_current_user_token
from app.presentation.api.dependencies.billing import get_billing_service

_EXPORT_SUBSCRIPTION_MESSAGE = (
    "Для выгрузок PDF и Excel нужна активная подписка организации. "
    "Оформите её в профиле."
)


async def require_active_subscription(
    token=Depends(get_current_user_token),
    billing: BillingService = Depends(get_billing_service),
) -> None:
    """Allow exports for admins always; moderators/volunteers need active org subscription."""
    if token.role == "admin":
        return

    org_id = token.org_id
    if org_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="У пользователя не задана организация",
        )

    snapshot = await billing.get_subscription(org_id)
    if snapshot.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=_EXPORT_SUBSCRIPTION_MESSAGE,
        )
