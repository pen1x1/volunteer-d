from pydantic import BaseModel

from app.presentation.api.contracts.auth.user_response import UserResponse


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
