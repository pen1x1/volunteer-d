from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import uuid

import httpx

from app.application.common.exceptions import ValidationError
from app.core import settings
from app.infrastructure.billing import SqlAlchemyBillingRepository
from app.models.organizations import Organization


@dataclass(frozen=True)
class SubscriptionSnapshot:
    org_id: int
    status: str
    expires_at: datetime | None


@dataclass(frozen=True)
class CheckoutResult:
    confirmation_url: str
    payment_id: str


class BillingService:
    def __init__(self, repo: SqlAlchemyBillingRepository) -> None:
        self._repo = repo

    async def get_subscription(self, org_id: int) -> SubscriptionSnapshot:
        org = await self._repo.get_organization_by_id(org_id)
        if org is None:
            raise ValidationError(f"Organization {org_id} not found")
        return SubscriptionSnapshot(
            org_id=org.id,
            status=self._effective_status(org),
            expires_at=org.subscription_expires_at,
        )

    async def create_checkout(self, org_id: int, user_id: int) -> CheckoutResult:
        if not settings.YOOKASSA_SHOP_ID or not settings.YOOKASSA_SECRET_KEY:
            raise ValidationError("YuKassa credentials are not configured")

        org = await self._repo.get_organization_by_id(org_id)
        if org is None:
            raise ValidationError(f"Organization {org_id} not found")

        amount = f"{settings.SUBSCRIPTION_PRICE_RUB:.2f}"
        idempotence_key = str(uuid.uuid4())
        payload = {
            "amount": {"value": amount, "currency": "RUB"},
            "capture": True,
            "confirmation": {
                "type": "redirect",
                "return_url": settings.YOOKASSA_RETURN_URL,
            },
            "description": f"Volunteer subscription for org #{org_id}",
            "metadata": {
                "org_id": str(org_id),
                "user_id": str(user_id),
                "source": "volunteer-platform",
            },
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                "https://api.yookassa.ru/v3/payments",
                json=payload,
                auth=(settings.YOOKASSA_SHOP_ID, settings.YOOKASSA_SECRET_KEY),
                headers={
                    "Idempotence-Key": idempotence_key,
                    "Content-Type": "application/json",
                },
            )

        if response.status_code >= 400:
            raise ValidationError(f"YuKassa create payment failed: {response.text}")

        body = response.json()
        payment_id = body.get("id")
        confirmation_url = body.get("confirmation", {}).get("confirmation_url")
        if not payment_id or not confirmation_url:
            raise ValidationError("Invalid YuKassa response: missing payment id or confirmation URL")

        await self._repo.create_or_update_payment(
            org_id=org_id,
            yookassa_payment_id=payment_id,
            status=body.get("status", "pending"),
            amount=float(body.get("amount", {}).get("value", amount)),
            currency=body.get("amount", {}).get("currency", "RUB"),
            description=body.get("description"),
            paid_at=None,
        )
        return CheckoutResult(confirmation_url=confirmation_url, payment_id=payment_id)

    async def process_webhook(self, event: dict) -> None:
        event_type = event.get("event")
        payment_obj = event.get("object") or {}
        payment_id = payment_obj.get("id")
        if not event_type or not payment_id:
            raise ValidationError("Invalid webhook payload")

        metadata = payment_obj.get("metadata") or {}
        org_id_raw = metadata.get("org_id")
        if org_id_raw is None:
            existing = await self._repo.get_payment_by_provider_id(payment_id)
            if existing is None:
                raise ValidationError("Payment metadata missing org_id")
            org_id = existing.org_id
        else:
            org_id = int(org_id_raw)

        paid_at = self._parse_paid_at(payment_obj.get("paid_at"))
        status = payment_obj.get("status", "pending")
        amount = float(payment_obj.get("amount", {}).get("value", settings.SUBSCRIPTION_PRICE_RUB))
        currency = payment_obj.get("amount", {}).get("currency", "RUB")
        description = payment_obj.get("description")

        await self._repo.create_or_update_payment(
            org_id=org_id,
            yookassa_payment_id=payment_id,
            status=status,
            amount=amount,
            currency=currency,
            description=description,
            paid_at=paid_at,
        )

        if event_type == "payment.succeeded":
            expires_at = datetime.now(timezone.utc) + timedelta(days=settings.SUBSCRIPTION_PERIOD_DAYS)
            await self._repo.update_org_subscription(
                org_id=org_id,
                status="active",
                expires_at=expires_at,
            )
        elif event_type == "payment.canceled":
            await self._repo.update_org_subscription(org_id=org_id, status="inactive", expires_at=None)

    @staticmethod
    def _parse_paid_at(raw: str | None) -> datetime | None:
        if not raw:
            return None
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))

    @staticmethod
    def _effective_status(org: Organization) -> str:
        if org.subscription_status != "active":
            return org.subscription_status
        if org.subscription_expires_at is None:
            return "inactive"
        now = datetime.now(timezone.utc)
        expires = org.subscription_expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        return "active" if expires >= now else "expired"
