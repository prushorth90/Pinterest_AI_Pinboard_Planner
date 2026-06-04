from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from mcp_server.server import tools

mcp = FastMCP(name="Pinboard MCP")


@mcp.tool()
def search_pins(query: str, limit: int = 20):
    return tools.search_pins(query=query, limit=limit)


@mcp.tool()
def get_pin_by_id(pin_id: str):
    return tools.get_pin_by_id(pin_id=pin_id)


@mcp.tool()
def create_board(name: str, description: str | None = None):
    return tools.create_board(name=name, description=description)


@mcp.tool()
def move_pin_to_board(pin_id: str, board_id: str):
    return tools.move_pin_to_board(pin_id=pin_id, board_id=board_id)


@mcp.tool()
def recommend_similar_pins(pin_id: str, limit: int = 10):
    return tools.recommend_similar_pins(pin_id=pin_id, limit=limit)


def main():
    mcp.run("stdio")


if __name__ == "__main__":
    main()
