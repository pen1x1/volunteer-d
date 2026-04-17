from dataclasses import dataclass


@dataclass(frozen=True)
class AuthUser:
    id: int
    email: str
    role_name: str
    org_id: int | None
    full_name: str | None = None
