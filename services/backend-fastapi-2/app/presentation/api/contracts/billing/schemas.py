from datetime import datetime

from pydantic import BaseModel, Field


class CheckoutRequest(BaseModel):
    org_id: int | None = Field(default=None, ge=1)


class CheckoutResponse(BaseModel):
    payment_id: str
    confirmation_url: str


class SubscriptionResponse(BaseModel):
    org_id: int
    status: str
    expires_at: datetime | None
