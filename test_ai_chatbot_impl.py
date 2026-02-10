"""
Test script to verify the AI Chatbot implementation
"""
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv("backend/.env")

# Import our implementation
from ai_chatbot_impl import AIChatbot


async def test_ai_chatbot():
    """Test the AI chatbot functionality"""
    
    # Initialize the chatbot
    chatbot = AIChatbot()
    
    # Test with a mock user ID
    user_id = "test-user-id"
    
    # Test creating a todo
    print("Testing AI Chatbot...")
    print("User: 'Add a task: Buy groceries'")
    
    response = await chatbot.process_message(
        user_message="Add a task: Buy groceries",
        user_id=user_id
    )
    
    print(f"AI Response: {response}")
    
    # Test getting todos
    print("\nUser: 'What are my tasks?'")
    
    response = await chatbot.process_message(
        user_message="What are my tasks?",
        user_id=user_id
    )
    
    print(f"AI Response: {response}")
    
    print("\nTest completed!")


if __name__ == "__main__":
    # Note: This test requires a valid OpenAI API key in the .env file
    # and may make actual API calls to OpenAI
    asyncio.run(test_ai_chatbot())