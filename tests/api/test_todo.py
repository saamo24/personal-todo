"""
Test cases for todo endpoints.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestTodoCRUD:
    """Test cases for todo CRUD operations."""

    async def test_create_todo_success(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test successful todo creation."""
        todo_data = {
            "title": "Test Todo",
            "description": "This is a test todo",
            "due_date": "2024-12-31",
        }
        response = await async_client.post(
            "/api/v1/todo/", json=todo_data, headers=auth_headers
        )

        assert response.status_code == status_codes["CREATED"]
        data = response.json()

        # Check response structure
        assert "id" in data
        assert data["title"] == todo_data["title"]
        assert data["description"] == todo_data["description"]
        assert data["due_date"] == todo_data["due_date"]
        assert data["is_completed"] is False
        assert "owner_id" in data
        assert "created_at" in data
        assert "updated_at" in data

    async def test_create_todo_minimal_data(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test todo creation with minimal required data."""
        todo_data = {"title": "Minimal Todo"}
        response = await async_client.post(
            "/api/v1/todo/", json=todo_data, headers=auth_headers
        )

        assert response.status_code == status_codes["CREATED"]
        data = response.json()

        assert data["title"] == todo_data["title"]
        assert data["description"] is None
        assert data["due_date"] is None
        assert data["is_completed"] is False

    async def test_create_todo_unauthorized(
        self,
        async_client: AsyncClient,
        status_codes,
    ):
        """Test todo creation without authentication."""
        todo_data = {"title": "Unauthorized Todo"}
        response = await async_client.post("/api/v1/todo/", json=todo_data)

        assert response.status_code == status_codes["UNAUTHORIZED"]

    async def test_get_todo_success(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test successful todo retrieval."""
        # First create a todo
        todo_data = {"title": "Get Test Todo", "description": "Todo for get test"}
        create_response = await async_client.post(
            "/api/v1/todo/", json=todo_data, headers=auth_headers
        )
        todo_id = create_response.json()["id"]

        # Now get the todo
        response = await async_client.get(
            f"/api/v1/todo/{todo_id}", headers=auth_headers
        )

        assert response.status_code == status_codes["OK"]
        data = response.json()

        assert data["id"] == todo_id
        assert data["title"] == todo_data["title"]
        assert data["description"] == todo_data["description"]

    async def test_get_todo_not_found(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test getting a non-existent todo."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = await async_client.get(
            f"/api/v1/todo/{fake_id}", headers=auth_headers
        )

        assert response.status_code == status_codes["NOT_FOUND"]
        data = response.json()
        assert data["detail"] == "Todo not found"

    async def test_update_todo_success(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test successful todo update."""
        # First create a todo
        todo_data = {"title": "Original Title", "description": "Original description"}
        create_response = await async_client.post(
            "/api/v1/todo/", json=todo_data, headers=auth_headers
        )
        todo_id = create_response.json()["id"]

        # Update the todo
        update_data = {
            "title": "Updated Title",
            "description": "Updated description",
            "due_date": create_response.json().get("due_date"),
            "is_completed": True,
        }
        response = await async_client.put(
            f"/api/v1/todo/{todo_id}", json=update_data, headers=auth_headers
        )

        assert response.status_code == status_codes["OK"]
        data = response.json()

        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]
        assert data["is_completed"] == update_data["is_completed"]

    async def test_update_todo_partial(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test partial todo update."""
        # First create a todo
        todo_data = {"title": "Original Title", "description": "Original description"}
        create_response = await async_client.post(
            "/api/v1/todo/", json=todo_data, headers=auth_headers
        )
        todo_id = create_response.json()["id"]

        # Update only the title
        update_data = {"title": "Updated Title Only"}
        response = await async_client.put(
            f"/api/v1/todo/{todo_id}", json=update_data, headers=auth_headers
        )

        assert response.status_code == status_codes["OK"]
        data = response.json()

        assert data["title"] == update_data["title"]
        assert data["description"] == todo_data["description"]

    async def test_update_todo_not_found(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test updating a non-existent todo."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        update_data = {"title": "Updated Title"}
        response = await async_client.put(
            f"/api/v1/todo/{fake_id}", json=update_data, headers=auth_headers
        )

        assert response.status_code == status_codes["NOT_FOUND"]
        data = response.json()
        assert data["detail"] == "Todo not found"

    async def test_delete_todo_success(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test successful todo deletion."""
        # First create a todo
        todo_data = {"title": "Todo to Delete"}
        create_response = await async_client.post(
            "/api/v1/todo/", json=todo_data, headers=auth_headers
        )
        todo_id = create_response.json()["id"]

        # Delete the todo
        response = await async_client.delete(
            f"/api/v1/todo/{todo_id}", headers=auth_headers
        )

        assert response.status_code == status_codes["NO_CONTENT"]

        # Verify the todo is deleted
        get_response = await async_client.get(
            f"/api/v1/todo/{todo_id}", headers=auth_headers
        )
        assert get_response.status_code == status_codes["NOT_FOUND"]

    async def test_delete_todo_not_found(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test deleting a non-existent todo."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = await async_client.delete(
            f"/api/v1/todo/{fake_id}", headers=auth_headers
        )

        assert response.status_code == status_codes["NOT_FOUND"]
        data = response.json()
        assert data["detail"] == "Todo not found"


@pytest.mark.asyncio
class TestTodoListAndFiltering:
    """Test cases for todo listing and filtering."""

    async def test_list_todos_empty(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test listing todos when none exist."""
        response = await async_client.get("/api/v1/todo/", headers=auth_headers)

        assert response.status_code == status_codes["OK"]
        data = response.json()
        assert data == []

    async def test_list_todos_with_data(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test listing todos with data."""
        # Create multiple todos
        todos_data = [
            {"title": "Todo 1", "description": "First todo"},
            {"title": "Todo 2", "description": "Second todo"},
            {"title": "Todo 3", "description": "Third todo"},
        ]

        created_todos = []
        for todo_data in todos_data:
            response = await async_client.post(
                "/api/v1/todo/", json=todo_data, headers=auth_headers
            )
            created_todos.append(response.json())

        # List all todos
        response = await async_client.get("/api/v1/todo/", headers=auth_headers)

        assert response.status_code == status_codes["OK"]
        data = response.json()
        assert len(data) == 3

        # Check that all created todos are in the response
        response_titles = [todo["title"] for todo in data]
        for todo_data in todos_data:
            assert todo_data["title"] in response_titles

    async def test_list_todos_filter_completed(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test filtering todos by completion status."""
        # Create todos with different completion statuses
        todos_data = [
            {"title": "Completed Todo", "is_completed": True},
            {"title": "Pending Todo", "is_completed": False},
        ]

        for todo_data in todos_data:
            # Create todo
            create_response = await async_client.post(
                "/api/v1/todo/",
                json={"title": todo_data["title"]},
                headers=auth_headers,
            )
            todo_id = create_response.json()["id"]

            # Update completion status if needed
            if todo_data["is_completed"]:
                await async_client.put(
                    f"/api/v1/todo/{todo_id}",
                    json={"is_completed": True},
                    headers=auth_headers,
                )

        # Filter completed todos
        response = await async_client.get(
            "/api/v1/todo/?completed=true", headers=auth_headers
        )

        assert response.status_code == status_codes["OK"]
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Completed Todo"
        assert data[0]["is_completed"] is True

        # Filter pending todos
        response = await async_client.get(
            "/api/v1/todo/?completed=false", headers=auth_headers
        )

        assert response.status_code == status_codes["OK"]
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Pending Todo"
        assert data[0]["is_completed"] is False


@pytest.mark.asyncio
class TestTodoCompletion:
    """Test cases for todo completion functionality."""

    async def test_set_is_completed_success(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test successful todo completion toggle."""
        # First create a todo
        todo_data = {"title": "Todo to Complete"}
        create_response = await async_client.post(
            "/api/v1/todo/", json=todo_data, headers=auth_headers
        )
        todo_id = create_response.json()["id"]

        # Initially should be incomplete
        assert create_response.json()["is_completed"] is False

        # Set as completed
        response = await async_client.post(
            f"/api/v1/todo/{todo_id}/set-is-completed", headers=auth_headers
        )

        assert response.status_code == status_codes["OK"]
        data = response.json()

        assert data["is_completed"] is True
        assert data["title"] == todo_data["title"]

    async def test_set_is_completed_not_found(
        self,
        async_client: AsyncClient,
        status_codes,
        auth_headers,
    ):
        """Test setting completion for a non-existent todo."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = await async_client.post(
            f"/api/v1/todo/{fake_id}/set-is-completed", headers=auth_headers
        )

        assert response.status_code == status_codes["NOT_FOUND"]
        data = response.json()
        assert data["detail"] == "Todo not found"

    async def test_set_is_completed_unauthorized(
        self,
        async_client: AsyncClient,
        status_codes,
    ):
        """Test setting completion without authentication."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = await async_client.post(f"/api/v1/todo/{fake_id}/set-is-completed")

        assert response.status_code == status_codes["UNAUTHORIZED"]


@pytest.mark.asyncio
class TestTodoAuthentication:
    """Test cases for todo authentication requirements."""

    async def test_all_endpoints_require_auth(
        self,
        async_client: AsyncClient,
        status_codes,
    ):
        """Test that all todo endpoints require authentication."""
        fake_id = "00000000-0000-0000-0000-000000000000"

        # Test all endpoints without auth headers
        endpoints = [
            ("GET", "/api/v1/todo/"),
            ("POST", "/api/v1/todo/", {"title": "Test"}),
            ("GET", f"/api/v1/todo/{fake_id}"),
            ("PUT", f"/api/v1/todo/{fake_id}", {"title": "Updated"}),
            ("DELETE", f"/api/v1/todo/{fake_id}"),
            ("POST", f"/api/v1/todo/{fake_id}/set-is-completed"),
        ]

        for method, url, *json_data in endpoints:
            if method == "GET":
                response = await async_client.get(url)
            elif method == "POST":
                response = await async_client.post(
                    url, json=json_data[0] if json_data else None
                )
            elif method == "PUT":
                response = await async_client.put(
                    url, json=json_data[0] if json_data else None
                )
            elif method == "DELETE":
                response = await async_client.delete(url)

            assert response.status_code == status_codes["UNAUTHORIZED"]
