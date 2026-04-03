#!/usr/bin/env bash
# Tear down DB tables via Docker Compose Postgres service.
# Usage: from repo root, ./scripts/db_teardown.sh
# Then re-run: docker compose exec -T postgres psql ... < scripts/migrations/001_initial_schema.sql
#
# Uses repo `.env` with `docker compose --env-file` when present (same as docker_up.sh).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${REPO_ROOT}/.env"

cd "${REPO_ROOT}"

if [[ -f "${ENV_FILE}" ]]; then
  docker compose --env-file "${ENV_FILE}" exec -T postgres \
    psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
    < "${SCRIPT_DIR}/db_teardown.sql"
else
  echo "warning: ${ENV_FILE} not found; running docker compose without --env-file" >&2
  docker compose exec -T postgres \
    psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
    < "${SCRIPT_DIR}/db_teardown.sql"
fi
