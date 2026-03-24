#!/usr/bin/env bash
# Run PostgreSQL MCP server (stdio). From repo root; loads ../.env for DATABASE_URL.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/backend"
exec uv run --env-file "$ROOT/.env" python -m app.mcp.postgres_mcp
