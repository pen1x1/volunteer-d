from dataclasses import dataclass


@dataclass(frozen=True)
class UserView:
    id: int
    email: str
    role: str
    org_id: int | None
    full_name: str | None = None
