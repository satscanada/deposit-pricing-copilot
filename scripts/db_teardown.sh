#!/usr/bin/env bash
# Tear down DB tables via Docker Compose Postgres service.
# Usage: from repo root, ./scripts/db_teardown.sh
# Then re-run: docker compose exec -T postgres psql ... < scripts/migrations/001_initial_schema.sql

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

docker compose -f "${REPO_ROOT}/docker-compose.yml" exec -T postgres \
  psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
  < "${SCRIPT_DIR}/db_teardown.sql"
