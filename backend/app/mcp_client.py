from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


@asynccontextmanager
async def mcp_session() -> AsyncIterator[ClientSession]:
    params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_server.server.main"],
        env={**os.environ},
        cwd=None,
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


def extract_tool_payload(result: Any) -> Any:
    """Best-effort extraction of structured data from CallToolResult."""
    if result is None:
        return None

    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        return structured

    content = getattr(result, "content", None)
    if not content:
        return None

    texts = []
    for item in content:
        text = getattr(item, "text", None)
        if text:
            texts.append(text)

    if texts:
        return "\n".join(texts)

    return None
