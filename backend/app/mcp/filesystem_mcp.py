"""MCP server: read-only pricing policy JSON from the configured policy directory."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from app.core.settings import get_settings
from app.mcp.policy_files import load_pricing_policy_file

mcp = FastMCP(
    "deposit-pricing-filesystem",
    instructions=(
        "Read-only policy JSON by product + tenor_months."
    ),
)


@mcp.tool()
def get_pricing_policy(product: str, tenor_months: int) -> dict[str, Any]:
    """Return pricing policy JSON for a product + tenor, or POLICY_NOT_FOUND.

    Scans `PRICING_POLICY_DIR` for `pricing_policy_*.json` files and matches
    `product` and `tenor_months` inside the document.
    """

    settings = get_settings()
    return load_pricing_policy_file(product, tenor_months, settings.pricing_policy_dir)


def main() -> None:
    """Run stdio MCP server."""

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
