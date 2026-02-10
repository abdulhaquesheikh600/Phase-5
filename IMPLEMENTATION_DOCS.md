# AI Todo Chatbot with MCP Integration

This project implements an AI-powered todo management system that uses Model Context Protocol (MCP) tools to enable natural language interactions with todo operations.

## Architecture

The system consists of three main components:

1. **MCP Server** (`mcp_server_impl.py`): Implements the backend functionality for todo operations (CRUD) that can be called by the AI agent
2. **MCP Handler** (`mcp_handler.py`): Provides a clean interface between the AI agent and the MCP server
3. **AI Chatbot** (`ai_chatbot_impl.py`): Uses OpenAI's API to process natural language and call MCP tools as needed

## Features

- Natural language processing for todo management
- Secure user authentication and data isolation
- MCP tools for creating, reading, updating, and deleting todos
- Conversation history maintenance
- Error handling and validation

## Implementation Details

### MCP Tools Available

- `create_todo`: Create a new todo item for a user
- `get_todos`: Get all todos for a user
- `update_todo`: Update an existing todo item
- `delete_todo`: Delete an existing todo item

### Security Measures

- User ID validation to ensure data isolation
- Input validation for all parameters
- Proper error handling to prevent information disclosure

## Usage

To use the AI chatbot:

1. Initialize the `AIChatbot` class
2. Call `process_message()` with the user's message, user ID, and optional conversation history
3. The AI will process the message and call appropriate MCP tools as needed
4. The response will contain the AI's reply to the user

## Testing

Run `test_ai_chatbot_impl.py` to test the basic functionality. Note that this requires a valid OpenAI API key in the environment.

## Future Improvements

- Enhanced error handling and logging
- Support for more complex todo operations
- Improved conversation context management
- Integration with the existing backend API