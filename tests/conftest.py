import asyncio
from collections.abc import AsyncGenerator
import pytest
from httpx import AsyncClient, ASGITransport
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core import db as core_database
from app.core.config import settings
from app.main import app


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture()
async def test_async_engine():
    """Create a test-specific async engine."""
    engine = create_async_engine(
        settings.async_database_url,
        pool_size=5,
        max_overflow=5,
        pool_timeout=30,
        pool_recycle=180,
    )
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture()
async def test_async_session_maker(test_async_engine):
    """Create a test-specific async session maker."""
    return async_sessionmaker(
        test_async_engine, class_=AsyncSession, expire_on_commit=False
    )


@pytest_asyncio.fixture()
async def async_db_session(test_async_engine, test_async_session_maker):
    """Create a clean database session for each test."""
    async with test_async_engine.begin() as conn:
        # Drop tables in correct order to handle foreign key constraints
        await conn.run_sync(SQLModel.metadata.drop_all)
        await conn.run_sync(SQLModel.metadata.create_all)

    async with test_async_session_maker() as session:
        yield session


@pytest_asyncio.fixture
async def async_client(
    async_db_session: AsyncSession
) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_async_session():
        yield async_db_session

    app.dependency_overrides[
        core_database.get_async_session
    ] = override_get_async_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


# Test constants for status codes
@pytest.fixture()
def status_codes():
    """Common HTTP status codes for testing."""
    return {
        "OK": 200,
        "CREATED": 201,
        "NO_CONTENT": 204,
        "BAD_REQUEST": 400,
        "UNAUTHORIZED": 401,
        "FORBIDDEN": 403,
        "NOT_FOUND": 404,
        "UNPROCESSABLE_ENTITY": 422,
        "INTERNAL_SERVER_ERROR": 500,
    }


@pytest.fixture()
def sample_user_data():
    """Sample user data for testing."""
    return {
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User",
        "password": "testpassword",
    }


@pytest_asyncio.fixture
async def auth_headers(async_client: AsyncClient, sample_user_data):
    """Create authentication headers for testing."""
    # Register a user
    await async_client.post("/api/v1/auth/register", json=sample_user_data)

    # Login to get token
    login_data = {
        "username": sample_user_data["username"],
        "password": sample_user_data["password"],
    }
    response = await async_client.post("/api/v1/auth/login", json=login_data)
    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}
