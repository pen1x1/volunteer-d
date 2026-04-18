from app.application.common.interfaces import TokenService
from app.auth.security import create_access_token


class JwtTokenService(TokenService):
    def create_access_token(self, *, subject: str, role: str, org_id: int | None = None) -> str:
        return create_access_token(subject=subject, role=role, org_id=org_id)
