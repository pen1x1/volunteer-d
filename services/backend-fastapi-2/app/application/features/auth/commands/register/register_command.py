from dataclasses import dataclass


@dataclass(frozen=True)
class RegisterCommand:
    email: str
    password: str
    role_name: str = "user"
    org_id: int | None = None
