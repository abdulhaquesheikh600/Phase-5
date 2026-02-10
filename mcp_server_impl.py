"""
MCP (Model Context Protocol) Server for Todo Task Operations

This module implements an MCP server that exposes
task operations as tools for AI agents to use.
"""
import asyncio
import json
from typing import Dict, Any, List
from pydantic import BaseModel
from sqlmodel import Session, select
from backend.src.db.session import get_session
from backend.src.models.todo import Todo, TodoCreate, TodoUpdate
from backend.src.models.user import User


class TodoInput(BaseModel):
    """Input schema for todo operations"""
    title: str
    description: str = None
    completed: bool = False
    user_id: str  # UUID as string


class TodoUpdateInput(BaseModel):
    """Input schema for todo update operations"""
    todo_id: str  # UUID as string
    title: str = None
    description: str = None
    completed: bool = None
    user_id: str  # UUID as string


class TodoDeleteInput(BaseModel):
    """Input schema for todo delete operations"""
    todo_id: str  # UUID as string
    user_id: str  # UUID as string


class TodoGetInput(BaseModel):
    """Input schema for todo get operations"""
    user_id: str  # UUID as string


class MCPServer:
    """MCP Server implementation for todo operations"""

    def __init__(self, session: Session):
        self.session = session

    async def create_todo(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new todo item"""
        try:
            input_data = TodoInput(**params)

            # Verify user exists
            user = self.session.get(User, input_data.user_id)
            if not user:
                return {"error": f"User with ID {input_data.user_id} not found"}

            # Create new todo
            todo_create = TodoCreate(
                title=input_data.title,
                description=input_data.description,
                completed=input_data.completed
            )

            db_todo = Todo(
                title=todo_create.title,
                description=todo_create.description,
                completed=todo_create.completed,
                user_id=user.id
            )

            self.session.add(db_todo)
            self.session.commit()
            self.session.refresh(db_todo)

            return {
                "success": True,
                "todo": {
                    "id": str(db_todo.id),
                    "title": db_todo.title,
                    "description": db_todo.description,
                    "completed": db_todo.completed,
                    "user_id": str(db_todo.user_id),
                    "created_at": db_todo.created_at.isoformat()
                }
            }
        except Exception as e:
            return {"error": f"Failed to create todo: {str(e)}"}

    async def get_todos(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get all todos for a user"""
        try:
            input_data = TodoGetInput(**params)

            # Verify user exists
            user = self.session.get(User, input_data.user_id)
            if not user:
                return {"error": f"User with ID {input_data.user_id} not found"}

            # Get todos for user
            statement = select(Todo).where(Todo.user_id == user.id)
            todos = self.session.exec(statement).all()

            todos_list = []
            for todo in todos:
                todos_list.append({
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "completed": todo.completed,
                    "user_id": str(todo.user_id),
                    "created_at": todo.created_at.isoformat(),
                    "updated_at": todo.updated_at.isoformat()
                })

            return {
                "success": True,
                "todos": todos_list
            }
        except Exception as e:
            return {"error": f"Failed to get todos: {str(e)}"}

    async def update_todo(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing todo item"""
        try:
            input_data = TodoUpdateInput(**params)

            # Verify user exists
            user = self.session.get(User, input_data.user_id)
            if not user:
                return {"error": f"User with ID {input_data.user_id} not found"}

            # Get the todo to update
            todo = self.session.get(Todo, input_data.todo_id)
            if not todo:
                return {"error": f"Todo with ID {input_data.todo_id} not found"}

            # Verify that the todo belongs to the user
            if str(todo.user_id) != input_data.user_id:
                return {"error": "Not authorized to update this todo"}

            # Prepare update data
            update_data = {}
            if input_data.title is not None:
                update_data["title"] = input_data.title
            if input_data.description is not None:
                update_data["description"] = input_data.description
            if input_data.completed is not None:
                update_data["completed"] = input_data.completed

            # Apply updates
            for field, value in update_data.items():
                setattr(todo, field, value)

            self.session.add(todo)
            self.session.commit()
            self.session.refresh(todo)

            return {
                "success": True,
                "todo": {
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "completed": todo.completed,
                    "user_id": str(todo.user_id),
                    "created_at": todo.created_at.isoformat(),
                    "updated_at": todo.updated_at.isoformat()
                }
            }
        except Exception as e:
            return {"error": f"Failed to update todo: {str(e)}"}

    async def delete_todo(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Delete an existing todo item"""
        try:
            input_data = TodoDeleteInput(**params)

            # Verify user exists
            user = self.session.get(User, input_data.user_id)
            if not user:
                return {"error": f"User with ID {input_data.user_id} not found"}

            # Get the todo to delete
            todo = self.session.get(Todo, input_data.todo_id)
            if not todo:
                return {"error": f"Todo with ID {input_data.todo_id} not found"}

            # Verify that the todo belongs to the user
            if str(todo.user_id) != input_data.user_id:
                return {"error": "Not authorized to delete this todo"}

            # Delete the todo
            self.session.delete(todo)
            self.session.commit()

            return {
                "success": True,
                "message": f"Todo with ID {input_data.todo_id} deleted successfully"
            }
        except Exception as e:
            return {"error": f"Failed to delete todo: {str(e)}"}

    def get_tools(self) -> List[Dict[str, Any]]:
        """Return the list of available tools"""
        return [
            {
                "name": "create_todo",
                "description": "Create a new todo item for a user",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Title of the todo"},
                        "description": {"type": "string", "description": "Description of the todo"},
                        "completed": {"type": "boolean", "description": "Whether the todo is completed", "default": False},
                        "user_id": {"type": "string", "description": "ID of the user who owns the todo"}
                    },
                    "required": ["title", "user_id"]
                }
            },
            {
                "name": "get_todos",
                "description": "Get all todos for a user",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "ID of the user whose todos to retrieve"}
                    },
                    "required": ["user_id"]
                }
            },
            {
                "name": "update_todo",
                "description": "Update an existing todo item",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "todo_id": {"type": "string", "description": "ID of the todo to update"},
                        "title": {"type": "string", "description": "New title of the todo (optional)"},
                        "description": {"type": "string", "description": "New description of the todo (optional)"},
                        "completed": {"type": "boolean", "description": "New completion status of the todo (optional)"},
                        "user_id": {"type": "string", "description": "ID of the user who owns the todo"}
                    },
                    "required": ["todo_id", "user_id"]
                }
            },
            {
                "name": "delete_todo",
                "description": "Delete an existing todo item",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "todo_id": {"type": "string", "description": "ID of the todo to delete"},
                        "user_id": {"type": "string", "description": "ID of the user who owns the todo"}
                    },
                    "required": ["todo_id", "user_id"]
                }
            }
        ]