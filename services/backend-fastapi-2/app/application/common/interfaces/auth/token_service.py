from typing import Protocol


class TokenService(Protocol):
    def create_access_token(self, *, subject: str, role: str, org_id: int | None = None) -> str: ...
