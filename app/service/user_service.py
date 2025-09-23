from datetime import timedelta
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.auth import create_access_token, verify_refresh_token
from app.repository.user_repository import UserRepository
from app.utils.security import (
    create_refresh_token,
    verify_password,
    get_password_hash as hash_password,
)
from app.models.user import User
from app.schemas.user.user_schema import Token, UserLogin, UserLoginResponse


class UserService:
    def __init__(self, session: AsyncSession):
        self.repo = UserRepository(session)

    async def register(
        self, username: str, first_name: str, last_name: str, password: str
    ) -> User:
        hashed = hash_password(password)
        return await self.repo.create(
            username=username,
            first_name=first_name,
            last_name=last_name,
            hashed_password=hashed,
        )

    async def authenticate(self, username: str, password: str) -> User | None:
        user = await self.repo.get_by_username(username=username)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.repo.get_by_id(user_id)

    async def login_user(self, credentials: UserLogin) -> UserLoginResponse:
        user = await self.authenticate(credentials.username, credentials.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Generate tokens
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user.username, "user_id": str(user.id)},
            expires_delta=access_token_expires,
        )
        refresh_token = create_refresh_token(
            data={"sub": user.username, "user_id": str(user.id)}
        )
        return UserLoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )

    async def refresh_access_token(self, refresh_token: str) -> Token:
        """Handles refresh token business logic."""
        payload = verify_refresh_token(refresh_token)
        if not payload:
            raise ValueError("Invalid refresh token")

        user_id = payload.get("user_id")
        if not user_id:
            raise ValueError("Invalid token payload")

        user = await self.get_by_id(user_id)
        if not user:
            raise ValueError("User is not found")

        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user.username, "user_id": str(user.id)},
            expires_delta=access_token_expires,
        )

        return Token(access_token=access_token, token_type="bearer")
