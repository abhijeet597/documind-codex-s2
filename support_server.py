"""MCP tools for searching support documents and orders."""
from mcp.server.fastmcp import FastMCP

from orders import find_order
from retriever import search

mcp = FastMCP("documind-support")


@mcp.tool()
def search_documents(question: str, top_k: int = 2) -> list[dict]:
    """Find support document passages matching a question."""
    return search(question, top_k)


@mcp.tool()
def get_order(order_id: str) -> dict | str:
    """Look up one active order by its ID."""
    order = find_order(order_id)
    if order is None:
        return f"Error: no active order found for {order_id.strip()}."
    return order


if __name__ == "__main__":
    mcp.run()
