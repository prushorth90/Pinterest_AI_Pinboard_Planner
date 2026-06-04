from __future__ import annotations

import json
import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from openai import OpenAI

from backend.app.mcp_client import extract_tool_payload, mcp_session
from backend.app.schemas import AgentChatRequest, AgentChatResponse
from backend.app.settings import settings

router = APIRouter()

_SYSTEM = """You are an assistant for a Pinterest-like pinboard app.

You must use the provided tools (MCP tools) to search pins, create boards, and move pins.
If the user asks to create a board, create it and move relevant pins.
If the user asks for similar pins, use recommend_similar_pins.
When unsure, ask a short clarifying question.
"""


def _openai_client() -> OpenAI:
    if not settings.openai_api_key:
        raise HTTPException(status_code=400, detail="OPENAI_API_KEY is not set")
    return OpenAI(api_key=settings.openai_api_key)


TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "search_pins",
            "description": "Search saved pins by semantic query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "limit": {"type": "integer", "default": 20},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_pin_by_id",
            "description": "Fetch a pin by id.",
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
            "description": "Move/add a pin to a board.",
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
                    "limit": {"type": "integer", "default": 10},
                },
                "required": ["pin_id"],
            },
        },
    },
]


@router.post("/chat", response_model=AgentChatResponse)
async def chat(payload: AgentChatRequest):
    client = _openai_client()

    messages: list[dict[str, Any]] = [
        {"role": "system", "content": _SYSTEM},
        {"role": "user", "content": payload.message},
    ]

    created_board_id: uuid.UUID | None = None
    moved_pin_ids: list[uuid.UUID] = []

    async with mcp_session() as session:
        for _step in range(8):
            resp = client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
            )

            choice = resp.choices[0]
            msg = choice.message

            # Tool calls
            if msg.tool_calls:
                messages.append(
                    {
                        "role": "assistant",
                        "content": msg.content or "",
                        "tool_calls": [tc.model_dump() for tc in msg.tool_calls],
                    }
                )

                for tc in msg.tool_calls:
                    name = tc.function.name
                    args = json.loads(tc.function.arguments or "{}")

                    result = await session.call_tool(name, args)
                    payload_out = extract_tool_payload(result)

                    if name == "create_board" and isinstance(payload_out, dict):
                        board_id = payload_out.get("id")
                        if isinstance(board_id, str):
                            try:
                                created_board_id = uuid.UUID(board_id)
                            except ValueError:
                                pass
                    if name == "move_pin_to_board" and isinstance(payload_out, dict):
                        pid = payload_out.get("pin_id")
                        if isinstance(pid, str):
                            try:
                                moved_pin_ids.append(uuid.UUID(pid))
                            except ValueError:
                                pass

                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": json.dumps(payload_out, default=str),
                        }
                    )

                continue

            # Final
            messages.append({"role": "assistant", "content": msg.content or ""})
            return AgentChatResponse(
                message=msg.content or "",
                created_board_id=created_board_id,
                moved_pin_ids=moved_pin_ids,
            )

    raise HTTPException(status_code=500, detail="Agent did not complete")
