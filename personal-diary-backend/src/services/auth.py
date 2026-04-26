import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.exceptions import AuthenticationException
from src.core.security import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from src.models.users import User
from src.schemas.auth import TokenPairResponse
from src.services.users import UserService


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_service = UserService(db)

    async def authenticate_user(self, email: str, password: str) -> User:
        user = await self.user_service.get_user_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationException(
                message="Incorrect email or password",
                details={"www_authenticate": "Bearer"},
            )
        return user

    def issue_token_pair(self, user: User) -> TokenPairResponse:
        sub = str(user.id)
        access_token = create_access_token(sub=sub)
        refresh_token = create_refresh_token(sub=sub)
        return TokenPairResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def refresh_token_pair(self, refresh_token: str) -> TokenPairResponse:
        try:
            payload = decode_token(refresh_token, expected_type="refresh")
        except TokenError as exc:
            raise AuthenticationException(
                message="Invalid refresh token",
                details={"www_authenticate": "Bearer"},
            ) from exc

        sub = payload["sub"]
        try:
            user_id = uuid.UUID(sub)
        except ValueError as exc:
            raise AuthenticationException(
                message="User for token not found",
                details={"www_authenticate": "Bearer"},
            ) from exc

        user = await self.user_service.get_user(user_id)
        if user is None:
            raise AuthenticationException(
                message="User for token not found",
                details={"www_authenticate": "Bearer"},
            )

        return self.issue_token_pair(user)
