"""
Test script to validate the core functionality of the AI Todo Chatbot
"""
import asyncio
import sys
import os
from uuid import uuid4

# Add the backend/src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend', 'src'))

from mcp_server.server import mcp
from ai_chatbot.chatbot import run_agent_turn
from models.user import User
from models.todo import Todo
from models.conversation import Conversation, Message


async def test_core_components():
    """Test the core components of the AI Todo Chatbot"""

    print("Testing core components of AI Todo Chatbot...\n")

    # Test 1: Check if MCP server is properly configured
    print("1. Testing MCP Server Configuration...")
    try:
        tools = mcp._tools
        expected_tools = {'add_task', 'list_tasks', 'update_task', 'complete_task', 'delete_task'}
        actual_tools = {tool.name for tool in tools.values()}

        if expected_tools.issubset(actual_tools):
            print("   ✓ MCP Server has all required tools:", expected_tools)
        else:
            missing = expected_tools - actual_tools
            print(f"   ✗ Missing tools: {missing}")

    except Exception as e:
        print(f"   ✗ MCP Server test failed: {e}")

    # Test 2: Check if models are properly defined
    print("\n2. Testing Model Definitions...")
    try:
        # Test User model
        user = User(email="test@example.com", password_hash="hashed_password")
        print("   ✓ User model defined correctly")

        # Test Todo model
        todo = Todo(title="Test Todo", completed=False, user_id=uuid4())
        print("   ✓ Todo model defined correctly")

        # Test Conversation model
        conversation = Conversation(user_id=uuid4(), title="Test Conversation")
        print("   ✓ Conversation model defined correctly")

        # Test Message model
        message = Message(conversation_id=uuid4(), role="user", content="Test message")
        print("   ✓ Message model defined correctly")

    except Exception as e:
        print(f"   ✗ Model definition test failed: {e}")

    # Test 3: Check if the agent turn function is available
    print("\n3. Testing AI Agent Integration...")
    try:
        # Just check if the function exists and has the right signature
        import inspect
        sig = inspect.signature(run_agent_turn)
        params = list(sig.parameters.keys())

        expected_params = ['user_message', 'user_id', 'conversation_history']
        if all(param in params for param in expected_params):
            print("   ✓ AI Agent function signature is correct")
        else:
            print(f"   ✗ AI Agent function signature mismatch. Expected: {expected_params}, Got: {params}")

    except Exception as e:
        print(f"   ✗ AI Agent integration test failed: {e}")

    # Test 4: Check if the chat endpoint is properly configured
    print("\n4. Testing Chat Endpoint Configuration...")
    try:
        from api.routes.chat import router
        # Check if the router has the required endpoints
        routes = [route.path for route in router.routes]
        required_paths = ["/{user_id}/chat", "/{user_id}/conversations", "/{user_id}/conversations/{conversation_id}/messages"]

        found_routes = []
        missing_routes = []
        for req_path in required_paths:
            found = any(req_path in route_path for route_path in routes)
            if found:
                found_routes.append(req_path)
            else:
                missing_routes.append(req_path)

        if not missing_routes:
            print("   ✓ All required chat endpoints are configured")
        else:
            print(f"   ✗ Missing chat endpoints: {missing_routes}")

    except Exception as e:
        print(f"   ✗ Chat endpoint test failed: {e}")

    print("\nCore component validation completed!")


if __name__ == "__main__":
    asyncio.run(test_core_components())