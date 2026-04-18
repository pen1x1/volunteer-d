from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    org_id: int | None
    full_name: str | None = None
