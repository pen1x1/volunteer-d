from datetime import datetime

from pydantic import BaseModel, Field


class OrgRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    contact: str | None = Field(None, max_length=255)


class OrgResponse(BaseModel):
    id: int
    name: str
    description: str | None
    contact: str | None
    subscription_status: str
    subscription_expires_at: datetime | None

    model_config = {"from_attributes": True}
