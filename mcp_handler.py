"""
MCP Handler for Todo Operations

This module provides a handler that connects the AI agent to the MCP server
for performing todo operations.
"""

from typing import Dict, Any, Callable
from contextlib import contextmanager
from backend.src.db.session import get_session, engine
from mcp_server_impl import MCPServer


@contextmanager
def get_mcp_server():
    """Context manager to get an MCP server instance with a database session"""
    with next(get_session()) as session:
        mcp_server = MCPServer(session)
        yield mcp_server


async def handle_tool_call(tool_name: str, tool_params: Dict[str, Any]) -> Dict[str, Any]:
    """Handle a tool call from the AI agent"""
    with get_mcp_server() as mcp_server:
        if tool_name == "create_todo":
            return await mcp_server.create_todo(tool_params)
        elif tool_name == "get_todos":
            return await mcp_server.get_todos(tool_params)
        elif tool_name == "update_todo":
            return await mcp_server.update_todo(tool_params)
        elif tool_name == "delete_todo":
            return await mcp_server.delete_todo(tool_params)
        else:
            return {"error": f"Unknown tool: {tool_name}"}


def get_available_tools() -> list:
    """Get the list of available tools"""
    with get_mcp_server() as mcp_server:
        return mcp_server.get_tools()