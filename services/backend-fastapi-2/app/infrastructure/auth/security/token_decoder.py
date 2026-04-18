from dataclasses import dataclass

from app.auth.security import TokenPayload, decode_access_token


@dataclass(frozen=True)
class AccessTokenPayload:
    subject: str
    role: str
    org_id: int | None
    issued_at: int
    expires_at: int


class JwtTokenDecoder:
    def decode(self, token: str) -> AccessTokenPayload:
        payload: TokenPayload = decode_access_token(token)
        return AccessTokenPayload(
            subject=payload.subject,
            role=payload.role,
            org_id=payload.org_id,
            issued_at=payload.issued_at,
            expires_at=payload.expires_at,
        )
