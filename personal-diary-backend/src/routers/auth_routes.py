from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from src.core.dependencies import CurrentUserDependency, DbSessionDependency
from src.schemas.auth import RefreshTokenRequest, TokenPairResponse
from src.schemas.users import UserResponse
from src.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

FormDataDependency = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post("/login", response_model=TokenPairResponse)
async def login(
    form_data: FormDataDependency,
    db: DbSessionDependency,
) -> TokenPairResponse:
    service = AuthService(db)
    user = await service.authenticate_user(form_data.username, form_data.password)
    return service.issue_token_pair(user)


@router.post("/refresh", response_model=TokenPairResponse)
async def refresh_tokens(
    payload: RefreshTokenRequest,
    db: DbSessionDependency,
) -> TokenPairResponse:
    service = AuthService(db)
    return await service.refresh_token_pair(payload.refresh_token)

@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def get_me(
    user: CurrentUserDependency,
) -> UserResponse:
    return UserResponse.model_validate(user)
