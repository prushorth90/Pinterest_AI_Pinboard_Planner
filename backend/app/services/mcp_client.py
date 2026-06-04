from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import timedelta

import anyio
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


@dataclass(frozen=True)
class MCPToolResult:
    structured: dict | None
    text: str | None
    is_error: bool


async def call_mcp_tool(*, tool: str, arguments: dict | None = None) -> MCPToolResult:
    server = StdioServerParameters(
        command="python",
        args=["-m", "mcp_server.server.main"],
        env={**os.environ},
    )

    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream, read_timeout_seconds=timedelta(seconds=30)) as session:
            await session.initialize()
            result = await session.call_tool(tool, arguments or {})

            structured = result.structuredContent
            text = None
            if not structured:
                parts = []
                for item in result.content:
                    if getattr(item, "type", None) == "text":
                        parts.append(getattr(item, "text", ""))
                text = "\n".join([p for p in parts if p]) or None

            return MCPToolResult(structured=structured, text=text, is_error=bool(result.isError))


def call_mcp_tool_sync(*, tool: str, arguments: dict | None = None) -> MCPToolResult:
    return anyio.run(lambda: call_mcp_tool(tool=tool, arguments=arguments))
