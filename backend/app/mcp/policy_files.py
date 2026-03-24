"""Resolve pricing policy JSON on disk by product + tenor (filesystem MCP helper)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_pricing_policy_file(
    product: str, tenor_months: int, policy_dir: Path
) -> dict[str, Any]:
    """Return policy dict or structured POLICY_NOT_FOUND (no raise for missing file)."""

    product_key = product.strip()
    tenor = int(tenor_months)
    if not policy_dir.is_dir():
        return {
            "error": "Policy directory does not exist.",
            "code": "POLICY_NOT_FOUND",
        }
    for path in sorted(policy_dir.glob("pricing_policy_*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if (
            data.get("product") == product_key
            and int(data.get("tenor_months", -1)) == tenor
        ):
            return {
                "found": True,
                "policy": data,
                "source_file": path.name,
            }
    return {
        "error": f"No policy for product={product_key!r} tenor_months={tenor}.",
        "code": "POLICY_NOT_FOUND",
    }
