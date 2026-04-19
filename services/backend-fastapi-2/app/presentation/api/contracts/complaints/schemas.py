from datetime import datetime

from pydantic import BaseModel, Field


class ComplaintRequest(BaseModel):
    object_id: int
    text: str = Field(..., min_length=1, max_length=2000)
    is_anonymous: bool = False


class ComplaintResponse(BaseModel):
    id: int
    object_id: int
    user_id: int | None
    text: str
    is_anonymous: bool
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ComplaintStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(new|in_review|approved|rejected|converted_to_task)$")


class ComplaintModerateRequest(BaseModel):
    decision: str = Field(..., pattern="^(approved|rejected)$")
    org_id: int | None = Field(None, description="Организация для задачи при одобрении")
