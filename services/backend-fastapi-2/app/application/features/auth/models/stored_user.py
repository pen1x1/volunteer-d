from dataclasses import dataclass


@dataclass(frozen=True)
class StoredUser:
    id: int
    email: str
    role: str
    org_id: int | None
    password_hash: str
    full_name: str | None = None
