from fastapi import APIRouter, Depends, HTTPException, status
from app.core.db import get_async_session
from app.core.auth import get_current_user
from app.schemas.user.user_schema import (
    RefreshTokenRequest,
    Token,
    UserCreate,
    UserLogin,
    UserLoginResponse,
    UserRead,
)
from app.service.user_service import UserService
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


async def get_user_service(session=Depends(get_async_session)):
    return UserService(session)


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate, users: UserService = Depends(get_user_service)
):
    exists = await users.repo.get_by_username(user_data.username)
    if exists:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = await users.register(
        user_data.username,
        user_data.first_name,
        user_data.last_name,
        user_data.password,
    )
    return user


@router.post("/login", response_model=UserLoginResponse)
async def login(
    user_credentials: UserLogin, users: UserService = Depends(get_user_service)
):
    """User login endpoint."""
    token_data = await users.login_user(user_credentials)
    return token_data


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: RefreshTokenRequest,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    """Refresh access token using a valid refresh token. Requires authentication."""
    return await service.refresh_access_token(refresh_token.refresh_token)
