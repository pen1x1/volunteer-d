from datetime import datetime

from pydantic import BaseModel, Field


class TaskResponse(BaseModel):
    id: int
    complaint_id: int
    org_id: int
    title: str
    status: str
    deadline: datetime | None
    accepted_by_org_id: int | None
    accepted_by_user_id: int | None
    accepted_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class VolunteerInfo(BaseModel):
    user_id: int
    full_name: str | None = None
    email: str | None = None
    assigned_at: datetime

    model_config = {"from_attributes": True}


class TaskDetailResponse(TaskResponse):
    volunteers: list[VolunteerInfo] = []


class TaskAcceptRequest(BaseModel):
    org_id: int
    deadline: datetime | None = None


class AssignVolunteersRequest(BaseModel):
    user_ids: list[int] = Field(..., min_length=1)


class TaskStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(new|accepted|in_progress|done|cancelled)$")
