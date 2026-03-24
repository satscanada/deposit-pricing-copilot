#!/usr/bin/env bash
# Run filesystem MCP server (stdio). From repo root; loads ../.env for PRICING_POLICY_DIR.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/backend"
exec uv run --env-file "$ROOT/.env" python -m app.mcp.filesystem_mcp
