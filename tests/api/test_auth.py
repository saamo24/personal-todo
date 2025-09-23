"""
Test cases for authentication endpoints.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestUserRegistration:
    """Test cases for user registration endpoint."""

    async def test_register_success(
        self,
        async_client: AsyncClient,
        status_codes,
    ):
        """Test successful user registration."""
        valid_user_data = {
            "username": "newuser",
            "first_name": "New",
            "last_name": "User",
            "password": "newuserpassword",
        }
        response = await async_client.post(
            "/api/v1/auth/register", json=valid_user_data
        )

        assert response.status_code == status_codes["CREATED"]
        data = response.json()

        # Check response structure
        assert "id" in data
        assert data["first_name"] == valid_user_data["first_name"]
        assert data["last_name"] == valid_user_data["last_name"]
        assert "username" not in data  # Should not return username in response
        assert "password" not in data  # Should never return password

    async def test_register_existing_username(
        self,
        async_client: AsyncClient,
        status_codes,
    ):
        """Test registration with an existing username."""
        # First, register the user
        sample_user_data = {
            "username": "testuser",
            "first_name": "Test",
            "last_name": "User",
            "password": "testpassword",
        }
        await async_client.post("/api/v1/auth/register", json=sample_user_data)

        # Attempt to register again with the same username
        response = await async_client.post(
            "/api/v1/auth/register", json=sample_user_data
        )

        assert response.status_code == status_codes["BAD_REQUEST"]
        data = response.json()
        assert data["detail"] == "Email already registered"
