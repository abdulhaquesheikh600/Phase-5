"""
Test script to verify the current backend functionality
"""
import asyncio
import sys
import os
from sqlmodel import Session, select
from datetime import datetime

# Add the backend/src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend', 'src'))

# Load environment variables from backend/.env
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), 'backend', '.env'))

from backend.src.db.session import engine, get_session
from backend.src.models.user import User
from backend.src.models.todo import Todo
from backend.src.models.conversation import Conversation, Message
from backend.src.core.security import get_password_hash


def test_models():
    """Test that all models work correctly with their relationships"""

    # Create tables
    from backend.src.db.session import create_db_and_tables
    create_db_and_tables()

    # Create a test user
    with Session(engine) as session:
        # Check if test user already exists
        existing_user = session.exec(select(User).where(User.email == "test@example.com")).first()

        if existing_user:
            print("Test user already exists, skipping creation")
            user = existing_user
        else:
            # Create a new user
            hashed_password = get_password_hash("testpassword")
            user = User(
                email="test@example.com",
                password_hash=hashed_password
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            print(f"Created user: {user.email} with ID: {user.id}")

        # Create a conversation for the user
        conversation = Conversation(
            user_id=user.id,
            title="Test Conversation"
        )
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        print(f"Created conversation: {conversation.title} with ID: {conversation.id}")

        # Create a message in the conversation
        message = Message(
            conversation_id=conversation.id,
            role="user",
            content="Hello, this is a test message!"
        )
        session.add(message)
        session.commit()
        session.refresh(message)
        print(f"Created message: {message.content} with ID: {message.id}")

        # Create a todo for the user
        todo = Todo(
            title="Test Todo",
            description="This is a test todo item",
            completed=False,
            user_id=user.id
        )
        session.add(todo)
        session.commit()
        session.refresh(todo)
        print(f"Created todo: {todo.title} with ID: {todo.id}")

        # Test relationships by querying
        user_with_relationships = session.get(User, user.id)
        print(f"User has {len(user_with_relationships.todos)} todos")
        print(f"User has {len(user_with_relationships.conversations)} conversations")

        conversation_with_messages = session.get(Conversation, conversation.id)
        print(f"Conversation has {len(conversation_with_messages.messages)} messages")

        print("All tests passed!")


if __name__ == "__main__":
    test_models()