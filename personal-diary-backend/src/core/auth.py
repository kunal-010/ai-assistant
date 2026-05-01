import uuid
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AuthenticationException
from src.core.security import TokenError, decode_token, oauth2_scheme
from src.database.session import get_db
from src.models.users import User
from src.services.users import UserService

AUTH_EXEMPT_PATHS = {
    "/": {"*"},
    "/health": {"*"},
    "/user/": {"POST"},
    "/user": {"POST"},
}
AUTH_EXEMPT_PREFIXES = (
    "/auth/login",
    "/auth/refresh",
    "/docs",
    "/redoc",
    "/openapi.json",
)

TokenDependency = Annotated[str | None, Depends(oauth2_scheme)]
DbSessionDependency = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user_optional(
    request: Request,
    token: TokenDependency,
    db: DbSessionDependency,
) -> User | None:
    user_sub = getattr(request.state, "user_sub", None)
    if user_sub is None and token:
        try:
            payload = decode_token(token=token, expected_type="access")
            parsed_sub = payload.get("sub")
            if isinstance(parsed_sub, str):
                user_sub = parsed_sub
        except TokenError:
            return None
    if user_sub is None:
        return None

    try:
        user_id = uuid.UUID(user_sub)
    except ValueError:
        return None

    service = UserService(db)
    return await service.get_user(user_id)


async def get_current_user(
    request: Request,
    token: TokenDependency,
    db: DbSessionDependency,
) -> User:
    user = await get_current_user_optional(request=request, token=token, db=db)
    if user is None:
        raise AuthenticationException(
            message="Could not validate credentials",
            details={"www_authenticate": "Bearer"},
        )
    return user


async def require_authentication(
    request: Request,
    token: TokenDependency,
    db: DbSessionDependency,
) -> None:
    path = request.url.path
    method = request.method

    if path in AUTH_EXEMPT_PATHS:
        allowed_methods = AUTH_EXEMPT_PATHS[path]
        if "*" in allowed_methods or method in allowed_methods:
            return

    if any(path.startswith(prefix) for prefix in AUTH_EXEMPT_PREFIXES):
        return

    await get_current_user(request=request, token=token, db=db)
