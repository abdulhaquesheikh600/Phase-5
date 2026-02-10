"""
AI Chatbot Module

This module contains the AI agent that interacts with users and uses MCP tools
to perform todo operations.
"""

import os
import json
from typing import Dict, Any, List
from openai import OpenAI
from mcp_handler import handle_tool_call, get_available_tools


class AIChatbot:
    """AI Chatbot that uses MCP tools for todo operations"""

    def __init__(self):
        # Initialize OpenAI client
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        # Get available tools from MCP server
        self.tools = get_available_tools()

    async def process_message(self, user_message: str, user_id: str, conversation_history: List[Dict[str, str]] = None) -> str:
        """Process a user message and return the AI response"""
        if conversation_history is None:
            conversation_history = []

        # Prepare messages for the AI
        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that helps users manage their todo lists. "
                           "Use the available tools to create, read, update, and delete todos. "
                           "Always ensure that operations are performed for the correct user."
            }
        ]

        # Add conversation history
        for msg in conversation_history:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        # Add the current user message
        messages.append({
            "role": "user",
            "content": user_message
        })

        # Call the AI with tools
        response = self.client.chat.completions.create(
            model="gpt-4-turbo",  # Using a capable model that supports tools
            messages=messages,
            tools=self.tools,
            tool_choice="auto"
        )

        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        # If the AI wants to call tools
        if tool_calls:
            # Add the AI's message to the conversation history
            messages.append(response_message)

            # Process each tool call
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)  # Safely parse JSON

                # Add user_id to function arguments if not present
                if "user_id" not in function_args:
                    function_args["user_id"] = user_id

                # Call the appropriate tool
                tool_response = await handle_tool_call(function_name, function_args)

                # Add the tool response to the messages
                messages.append({
                    "role": "tool",
                    "content": str(tool_response),
                    "tool_call_id": tool_call.id
                })

            # Get the final response from the AI after processing tools
            final_response = self.client.chat.completions.create(
                model="gpt-4-turbo",
                messages=messages
            )

            return final_response.choices[0].message.content
        else:
            # If no tools were called, return the AI's direct response
            return response_message.content