from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth import get_current_user
from src.database.session import get_db
from src.models.users import User
from src.schemas.auth import LogoutResponse, RefreshTokenRequest, TokenPairResponse
from src.schemas.users import UserResponse
from src.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenPairResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> TokenPairResponse:
    service = AuthService(db)
    user = await service.authenticate_user(form_data.username, form_data.password)
    return service.issue_token_pair(user)


@router.post("/refresh", response_model=TokenPairResponse)
async def refresh_tokens(
    payload: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenPairResponse:
    service = AuthService(db)
    return await service.refresh_token_pair(payload.refresh_token)


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    _: User = Depends(get_current_user),
) -> LogoutResponse:
    return LogoutResponse()


@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def get_me(
    user: User = Depends(get_current_user),
) -> UserResponse:
    return UserResponse.model_validate(user)
