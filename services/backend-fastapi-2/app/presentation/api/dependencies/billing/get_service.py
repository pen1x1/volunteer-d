from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.features.billing import BillingService
from app.infrastructure.billing import SqlAlchemyBillingRepository
from app.presentation.api.dependencies.auth.get_db_session import get_db_session


def get_billing_service(session: AsyncSession = Depends(get_db_session)) -> BillingService:
    return BillingService(SqlAlchemyBillingRepository(session))
