from dataclasses import dataclass

from app.application.features.auth.models.user_view import UserView


@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str
    token_type: str
    user: UserView
