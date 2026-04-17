from typing import Protocol


class RoleRepository(Protocol):
    async def get_id_by_name(self, role_name: str) -> int | None: ...
