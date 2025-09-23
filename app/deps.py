from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import select

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import AsyncDBSession, get_async_session
from app.service.cache_service import CacheService
from app.service.todo_service import TodoService
from app.service.user_service import UserService
from app.utils.security import verify_token
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    session: AsyncDBSession,
    token: str = Depends(oauth2_scheme),
) -> User:
    """Get current authenticated user from JWT token."""
    payload = verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id: str | None = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    statement = select(User).where(User.id == user_id)
    result = await session.exec(statement)
    user = result.first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


def get_user_service(session=Depends(get_async_session)):
    return UserService(session)


def get_cache_service():
    return CacheService()


def get_todo_service(
    session: AsyncSession = Depends(get_async_session),
    cache: CacheService = Depends(get_cache_service),
):
    return TodoService(session, cache)
