"""
Comprehensive end-to-end tests for the Todo Web Application
Verifies complete application functionality according to the specification
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from passlib.context import CryptContext
import uuid
from datetime import datetime

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'skills', 'backend-core'))

from main import app
from database import get_session
from models import User, Todo
from utils import create_access_token

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Create an in-memory SQLite database for testing
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@pytest.fixture(name="session")
def session_fixture():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_complete_application_flow(client: TestClient, session: Session):
    """
    Test the complete application flow:
    1. User registration
    2. User login
    3. Todo creation
    4. Todo retrieval
    5. Todo update
    6. Todo deletion
    7. Multi-user isolation
    """
    
    # Step 1: Register a new user
    registration_response = client.post(
        "/auth/register",
        json={
            "email": "testuser@example.com",
            "password": "securepassword123"
        }
    )
    assert registration_response.status_code == 200
    user_data = registration_response.json()
    assert "id" in user_data
    assert user_data["email"] == "testuser@example.com"
    
    # Verify user was created in the database
    user_id = uuid.UUID(user_data["id"])
    created_user = session.get(User, user_id)
    assert created_user is not None
    assert created_user.email == "testuser@example.com"
    
    # Step 2: Login the user
    login_response = client.post(
        "/auth/login",
        json={
            "email": "testuser@example.com",
            "password": "securepassword123"
        }
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    assert login_data["token_type"] == "bearer"
    
    # Extract the token
    token = login_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Step 3: Create a todo
    todo_response = client.post(
        "/api/v1/todos/",
        json={
            "title": "Test Todo",
            "description": "This is a test todo item",
            "completed": False
        },
        headers=headers
    )
    assert todo_response.status_code == 200
    todo_data = todo_response.json()
    assert todo_data["title"] == "Test Todo"
    assert todo_data["description"] == "This is a test todo item"
    assert todo_data["completed"] is False
    assert uuid.UUID(todo_data["id"])  # Verify it's a valid UUID
    assert uuid.UUID(todo_data["user_id"]) == user_id  # Verify it belongs to the user
    
    # Verify todo was created in the database
    todo_id = uuid.UUID(todo_data["id"])
    created_todo = session.get(Todo, todo_id)
    assert created_todo is not None
    assert created_todo.title == "Test Todo"
    assert created_todo.user_id == user_id
    
    # Step 4: Retrieve the todo
    get_todo_response = client.get(
        f"/api/v1/todos/{todo_id}",
        headers=headers
    )
    assert get_todo_response.status_code == 200
    retrieved_todo = get_todo_response.json()
    assert retrieved_todo["id"] == str(todo_id)
    assert retrieved_todo["title"] == "Test Todo"
    
    # Step 5: Retrieve all todos for the user
    get_all_todos_response = client.get(
        "/api/v1/todos/",
        headers=headers
    )
    assert get_all_todos_response.status_code == 200
    todos_list = get_all_todos_response.json()
    assert len(todos_list) == 1
    assert todos_list[0]["id"] == str(todo_id)
    assert todos_list[0]["title"] == "Test Todo"
    
    # Step 6: Update the todo
    update_response = client.put(
        f"/api/v1/todos/{todo_id}",
        json={
            "title": "Updated Test Todo",
            "completed": True
        },
        headers=headers
    )
    assert update_response.status_code == 200
    updated_todo = update_response.json()
    assert updated_todo["id"] == str(todo_id)
    assert updated_todo["title"] == "Updated Test Todo"
    assert updated_todo["completed"] is True
    
    # Verify update in database
    updated_todo_db = session.get(Todo, todo_id)
    assert updated_todo_db.title == "Updated Test Todo"
    assert updated_todo_db.completed is True
    
    # Step 7: Test multi-user isolation
    # Create a second user
    registration_response_2 = client.post(
        "/auth/register",
        json={
            "email": "testuser2@example.com",
            "password": "securepassword123"
        }
    )
    assert registration_response_2.status_code == 200
    user_data_2 = registration_response_2.json()
    user_id_2 = uuid.UUID(user_data_2["id"])
    assert user_data_2["email"] == "testuser2@example.com"
    
    # Login as second user
    login_response_2 = client.post(
        "/auth/login",
        json={
            "email": "testuser2@example.com",
            "password": "securepassword123"
        }
    )
    assert login_response_2.status_code == 200
    login_data_2 = login_response_2.json()
    token_2 = login_data_2["access_token"]
    headers_2 = {"Authorization": f"Bearer {token_2}"}
    
    # Second user should not see first user's todo
    get_todos_as_user2 = client.get(
        "/api/v1/todos/",
        headers=headers_2
    )
    assert get_todos_as_user2.status_code == 200
    user2_todos = get_todos_as_user2.json()
    assert len(user2_todos) == 0  # Second user should have no todos
    
    # Second user should not be able to access first user's todo
    get_first_user_todo_as_user2 = client.get(
        f"/api/v1/todos/{todo_id}",
        headers=headers_2
    )
    assert get_first_user_todo_as_user2.status_code == 404  # Not found due to isolation
    
    # Step 8: Delete the todo
    delete_response = client.delete(
        f"/api/v1/todos/{todo_id}",
        headers=headers
    )
    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "Todo deleted successfully"
    
    # Verify todo was deleted from database
    deleted_todo = session.get(Todo, todo_id)
    assert deleted_todo is None
    
    # Verify user still exists
    still_existing_user = session.get(User, user_id)
    assert still_existing_user is not None


def test_unauthorized_access(client: TestClient):
    """
    Test that unauthorized access is properly blocked
    """
    # Try to access protected endpoint without token
    response = client.get("/api/v1/todos/")
    assert response.status_code == 401
    
    # Try to access protected endpoint with invalid token
    response = client.get(
        "/api/v1/todos/",
        headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401


def test_duplicate_email_registration(client: TestClient, session: Session):
    """
    Test that duplicate email registration is properly handled
    """
    # Register a user
    client.post(
        "/auth/register",
        json={
            "email": "unique@example.com",
            "password": "securepassword123"
        }
    )
    
    # Try to register with the same email
    duplicate_response = client.post(
        "/auth/register",
        json={
            "email": "unique@example.com",
            "password": "anotherpassword"
        }
    )
    
    assert duplicate_response.status_code == 422  # Validation error


def test_incorrect_login_credentials(client: TestClient):
    """
    Test that incorrect login credentials are properly handled
    """
    # Try to login with non-existent user
    response = client.post(
        "/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "somepassword"
        }
    )
    assert response.status_code == 401
    
    # Register a user first
    client.post(
        "/auth/register",
        json={
            "email": "login-test@example.com",
            "password": "correctpassword"
        }
    )
    
    # Try to login with wrong password
    response = client.post(
        "/auth/login",
        json={
            "email": "login-test@example.com",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401


if __name__ == "__main__":
    pytest.main([__file__, "-v"])