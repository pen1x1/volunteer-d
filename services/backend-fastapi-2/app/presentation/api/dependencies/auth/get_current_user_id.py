from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.infrastructure.auth.security import JwtTokenDecoder
from app.presentation.api.dependencies.common.http_errors import raise_unauthorized

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> int:
    if credentials is None:
        raise_unauthorized("Not authenticated")

    try:
        payload = JwtTokenDecoder().decode(credentials.credentials)
        return int(payload.subject)
    except ValueError:
        raise_unauthorized("Invalid token")
