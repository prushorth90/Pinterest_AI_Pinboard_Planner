from __future__ import annotations

import json

from openai import OpenAI

from ..settings import settings
from .mcp_client import call_mcp_tool_sync


SYSTEM_PROMPT = """You are an AI assistant for an AI Pinboard Planner app.

You must use the provided tools to search pins, create boards, and move pins to boards.
Do not claim you moved pins or created boards unless the corresponding tool calls succeeded.
When creating a board, pick a concise, user-friendly name.
Return a short summary of what you did and what you found.
"""


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_pins",
            "description": "Search saved pins using semantic similarity (vector search) or keyword fallback.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "limit": {"type": "integer", "default": 10},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_pin_by_id",
            "description": "Get a pin by id.",
            "parameters": {
                "type": "object",
                "properties": {"pin_id": {"type": "string"}},
                "required": ["pin_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_board",
            "description": "Create a new board.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "move_pin_to_board",
            "description": "Add a pin to a board.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pin_id": {"type": "string"},
                    "board_id": {"type": "string"},
                },
                "required": ["pin_id", "board_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_similar_pins",
            "description": "Recommend pins similar to a given pin.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pin_id": {"type": "string"},
                    "limit": {"type": "integer", "default": 5},
                },
                "required": ["pin_id"],
            },
        },
    },
]


def run_agent(message: str) -> tuple[str, dict | None]:
    if not settings.openai_api_key:
        return (
            "OPENAI_API_KEY is not set. Add it to your .env to enable /agent/chat.",
            None,
        )

    client = OpenAI(api_key=settings.openai_api_key)

    messages: list[dict] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]

    tool_data: dict = {"tools_called": []}

    for _ in range(8):
        resp = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )

        choice = resp.choices[0]
        msg = choice.message

        if msg.tool_calls:
            messages.append(
                {
                    "role": "assistant",
                    "content": msg.content or "",
                    "tool_calls": [tc.model_dump() for tc in msg.tool_calls],
                }
            )

            for tc in msg.tool_calls:
                tool_name = tc.function.name
                args = json.loads(tc.function.arguments or "{}")

                result = call_mcp_tool_sync(tool=tool_name, arguments=args)
                tool_data["tools_called"].append(
                    {
                        "tool": tool_name,
                        "input": args,
                        "is_error": result.is_error,
                        "structured": result.structured,
                        "text": result.text,
                    }
                )

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(result.structured or {"text": result.text, "is_error": result.is_error}),
                    }
                )

            continue

        final_text = msg.content or ""
        return final_text, tool_data

    return "I hit the tool-calling iteration limit. Try rephrasing your request.", tool_data
