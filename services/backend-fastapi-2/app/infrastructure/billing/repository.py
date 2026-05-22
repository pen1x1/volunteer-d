from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.organizations import Organization, OrganizationPayment


class SqlAlchemyBillingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_organization_by_id(self, org_id: int) -> Organization | None:
        result = await self._session.execute(
            select(Organization).where(Organization.id == org_id)
        )
        return result.scalar_one_or_none()

    async def update_org_subscription(
        self,
        *,
        org_id: int,
        status: str,
        expires_at: datetime | None,
    ) -> Organization:
        org = await self.get_organization_by_id(org_id)
        if org is None:
            raise ValueError(f"Organization {org_id} not found")
        org.subscription_status = status
        org.subscription_expires_at = expires_at
        await self._session.flush()
        await self._session.refresh(org)
        return org

    async def get_payment_by_provider_id(
        self, yookassa_payment_id: str
    ) -> OrganizationPayment | None:
        result = await self._session.execute(
            select(OrganizationPayment).where(
                OrganizationPayment.yookassa_payment_id == yookassa_payment_id
            )
        )
        return result.scalar_one_or_none()

    async def create_or_update_payment(
        self,
        *,
        org_id: int,
        yookassa_payment_id: str,
        status: str,
        amount: float,
        currency: str,
        description: str | None,
        paid_at: datetime | None,
    ) -> OrganizationPayment:
        payment = await self.get_payment_by_provider_id(yookassa_payment_id)
        if payment is None:
            payment = OrganizationPayment(
                org_id=org_id,
                yookassa_payment_id=yookassa_payment_id,
                status=status,
                amount=Decimal(str(amount)),
                currency=currency,
                description=description,
                paid_at=paid_at,
            )
            self._session.add(payment)
        else:
            payment.org_id = org_id
            payment.status = status
            payment.amount = Decimal(str(amount))
            payment.currency = currency
            payment.description = description
            payment.paid_at = paid_at
        await self._session.flush()
        await self._session.refresh(payment)
        return payment
