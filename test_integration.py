"""
Integration tests for the Todo Web Application
Testing multi-user data isolation and authentication flows
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from passlib.context import CryptContext

from skills.backend-core.main import app
from skills.backend-core.database import get_session
from skills.backend-core.models import User, Todo
from skills.backend-core.utils import create_access_token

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


def get_test_token(user_id: str, email: str):
    """Helper function to create a test JWT token"""
    return create_access_token(
        data={"sub": user_id, "email": email}
    )


def test_user_registration(client: TestClient):
    """Test user registration flow"""
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["email"] == "test@example.com"


def test_user_login(client: TestClient, session: Session):
    """Test user login flow"""
    # First, create a user
    hashed_password = pwd_context.hash("testpassword123")
    user = User(email="login@example.com", password_hash=hashed_password)
    session.add(user)
    session.commit()
    session.refresh(user)

    # Attempt login
    response = client.post(
        "/auth/login",
        json={
            "email": "login@example.com",
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_create_todo_with_authentication(client: TestClient, session: Session):
    """Test creating a todo with authentication"""
    # Create a user
    hashed_password = pwd_context.hash("testpassword123")
    user = User(email="todo@example.com", password_hash=hashed_password)
    session.add(user)
    session.commit()
    session.refresh(user)

    # Get a token for the user
    token = get_test_token(str(user.id), user.email)

    # Create a todo
    response = client.post(
        "/api/v1/todos/",
        json={
            "title": "Test Todo",
            "description": "This is a test todo",
            "completed": False
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Todo"
    assert data["user_id"] == user.id


def test_get_user_todos_only(client: TestClient, session: Session):
    """Test that users can only access their own todos"""
    # Create two users
    hashed_password = pwd_context.hash("testpassword123")
    user1 = User(email="user1@example.com", password_hash=hashed_password)
    user2 = User(email="user2@example.com", password_hash=hashed_password)
    session.add(user1)
    session.add(user2)
    session.commit()
    session.refresh(user1)
    session.refresh(user2)

    # Create todos for user1
    todo1 = Todo(title="User1 Todo 1", user_id=user1.id, completed=False)
    todo2 = Todo(title="User1 Todo 2", user_id=user1.id, completed=True)
    session.add(todo1)
    session.add(todo2)
    session.commit()

    # Create todos for user2
    todo3 = Todo(title="User2 Todo 1", user_id=user2.id, completed=False)
    session.add(todo3)
    session.commit()

    # Get token for user1
    token1 = get_test_token(str(user1.id), user1.email)

    # Get user1's todos
    response = client.get(
        "/api/v1/todos/",
        headers={"Authorization": f"Bearer {token1}"}
    )
    assert response.status_code == 200
    user1_todos = response.json()
    
    # Verify user1 only sees their own todos
    assert len(user1_todos) == 2
    for todo in user1_todos:
        assert todo["user_id"] == user1.id


def test_todo_isolation_between_users(client: TestClient, session: Session):
    """Test that users cannot access other users' todos"""
    # Create two users
    hashed_password = pwd_context.hash("testpassword123")
    user1 = User(email="user1@example.com", password_hash=hashed_password)
    user2 = User(email="user2@example.com", password_hash=hashed_password)
    session.add(user1)
    session.add(user2)
    session.commit()
    session.refresh(user1)
    session.refresh(user2)

    # Create a todo for user1
    todo1 = Todo(title="User1's Private Todo", user_id=user1.id, completed=False)
    session.add(todo1)
    session.commit()
    session.refresh(todo1)

    # Get token for user2
    token2 = get_test_token(str(user2.id), user2.email)

    # Try to access user1's todo as user2
    response = client.get(
        f"/api/v1/todos/{todo1.id}",
        headers={"Authorization": f"Bearer {token2}"}
    )
    
    # This should fail since user2 doesn't own this todo
    assert response.status_code == 404  # Todo not found due to ownership check


def test_update_todo_authentication(client: TestClient, session: Session):
    """Test that users can only update their own todos"""
    # Create two users
    hashed_password = pwd_context.hash("testpassword123")
    user1 = User(email="user1@example.com", password_hash=hashed_password)
    user2 = User(email="user2@example.com", password_hash=hashed_password)
    session.add(user1)
    session.add(user2)
    session.commit()
    session.refresh(user1)
    session.refresh(user2)

    # Create a todo for user1
    todo1 = Todo(title="User1's Todo", user_id=user1.id, completed=False)
    session.add(todo1)
    session.commit()
    session.refresh(todo1)

    # Get token for user2
    token2 = get_test_token(str(user2.id), user2.email)

    # Try to update user1's todo as user2
    response = client.put(
        f"/api/v1/todos/{todo1.id}",
        json={"title": "Hacked Todo"},
        headers={"Authorization": f"Bearer {token2}"}
    )
    
    # This should fail since user2 doesn't own this todo
    assert response.status_code == 404  # Todo not found due to ownership check


def test_delete_todo_authentication(client: TestClient, session: Session):
    """Test that users can only delete their own todos"""
    # Create two users
    hashed_password = pwd_context.hash("testpassword123")
    user1 = User(email="user1@example.com", password_hash=hashed_password)
    user2 = User(email="user2@example.com", password_hash=hashed_password)
    session.add(user1)
    session.add(user2)
    session.commit()
    session.refresh(user1)
    session.refresh(user2)

    # Create a todo for user1
    todo1 = Todo(title="User1's Todo", user_id=user1.id, completed=False)
    session.add(todo1)
    session.commit()
    session.refresh(todo1)

    # Get token for user2
    token2 = get_test_token(str(user2.id), user2.email)

    # Try to delete user1's todo as user2
    response = client.delete(
        f"/api/v1/todos/{todo1.id}",
        headers={"Authorization": f"Bearer {token2}"}
    )
    
    # This should fail since user2 doesn't own this todo
    assert response.status_code == 404  # Todo not found due to ownership check

    # Verify the todo still exists
    token1 = get_test_token(str(user1.id), user1.email)
    response = client.get(
        f"/api/v1/todos/{todo1.id}",
        headers={"Authorization": f"Bearer {token1}"}
    )
    assert response.status_code == 200  # Todo still accessible by owner