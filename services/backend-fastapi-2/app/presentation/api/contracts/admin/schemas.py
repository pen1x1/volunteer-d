from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserAdminResponse(BaseModel):
    id: int
    email: str
    full_name: str | None
    role_id: int
    role_name: str
    org_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class UserAdminUpdate(BaseModel):
    full_name: str | None = Field(None, max_length=255)
    role_name: str | None = None
    org_id: int | None = None


class ResetPasswordRequest(BaseModel):
    new_password: str = Field(..., min_length=6)


class StatsResponse(BaseModel):
    users: int
    organizations: int
    complaints: int
    tasks: int
    volunteers: int
    moderators: int
    admins: int
    complaints_new: int
    complaints_in_review: int
    complaints_approved: int
    complaints_rejected: int
    complaints_converted_to_task: int
    tasks_new: int
    tasks_accepted: int
    tasks_in_progress: int
    tasks_done: int
    tasks_cancelled: int
    organizations_subscription_active: int
    organizations_subscription_inactive: int
    organizations_subscription_expired: int
