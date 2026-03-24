#!/usr/bin/env bash
# Start the FastAPI app with repo-root `.env` (DATABASE_URL, LITELLM_* / LLM_MODEL for Phase 4+, …).
# Usage: from repo root, ./scripts/run_api.sh
# Optional: UVICORN_RELOAD=false ./scripts/run_api.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${REPO_ROOT}/.env"

cd "${REPO_ROOT}/backend"

RELOAD_FLAG=(--reload)
if [[ "${UVICORN_RELOAD:-true}" == "false" ]]; then
  RELOAD_FLAG=()
fi

if [[ -f "${ENV_FILE}" ]]; then
  exec uv run --env-file "${ENV_FILE}" uvicorn app.main:app "${RELOAD_FLAG[@]}" --host 127.0.0.1 --port 8000
else
  echo "warning: ${ENV_FILE} not found; relying on process environment only" >&2
  exec uv run uvicorn app.main:app "${RELOAD_FLAG[@]}" --host 127.0.0.1 --port 8000
fi
