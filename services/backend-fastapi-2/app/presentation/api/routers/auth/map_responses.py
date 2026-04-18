from app.application.features.auth.models import TokenPair, UserView
from app.presentation.api.contracts.auth import TokenResponse, UserResponse


def to_user_response(user: UserView) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        role=user.role,
        org_id=user.org_id,
        full_name=user.full_name,
    )


def to_token_response(token_pair: TokenPair) -> TokenResponse:
    return TokenResponse(
        access_token=token_pair.access_token,
        refresh_token=token_pair.refresh_token,
        token_type=token_pair.token_type,
        user=to_user_response(token_pair.user),
    )
