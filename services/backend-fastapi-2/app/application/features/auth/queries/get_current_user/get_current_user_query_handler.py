from app.application.common.exceptions import NotFoundError
from app.application.common.interfaces import UserQueryRepository
from app.application.features.auth.models.user_view import UserView
from app.application.features.auth.queries.get_current_user.get_current_user_query import GetCurrentUserQuery


class GetCurrentUserQueryHandler:
    def __init__(self, *, users: UserQueryRepository) -> None:
        self._users = users

    async def handle(self, query: GetCurrentUserQuery) -> UserView:
        user = await self._users.get_by_id(query.user_id)
        if user is None:
            raise NotFoundError("User not found")
        return UserView(
            id=user.id,
            email=user.email,
            role=user.role_name,
            org_id=user.org_id,
            full_name=user.full_name,
        )
