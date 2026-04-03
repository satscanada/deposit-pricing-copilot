#!/usr/bin/env bash
# Stop the stack and drop application tables (customers, customer_signals, pricing_audit).
# Optional: pass -v / --volumes to also remove Compose volumes (complete Postgres data wipe).
#
# Order: run db_teardown.sql while Postgres is still up, then docker compose down.
#
# Usage (from repo root):
#   ./scripts/docker_cleanup.sh
#   ./scripts/docker_cleanup.sh -v              # teardown tables + down + remove volumes
#   ./scripts/docker_cleanup.sh --help
#
# After volume wipe, next start needs migration + seed again (e.g. ./scripts/docker_up.sh).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${ROOT}/.env"

cd "${ROOT}"

REMOVE_VOLUMES=false
for a in "$@"; do
  case "$a" in
    -v|--volumes) REMOVE_VOLUMES=true ;;
  esac
done

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "Usage: $0 [docker compose down options...]"
  echo "  1) Runs scripts/db_teardown.sql if Postgres is running"
  echo "  2) docker compose --profile demo down --remove-orphans [your args]"
  echo "  Typical:"
  echo "    $0           # stop containers + drop app tables (empty schema remains)"
  echo "    $0 -v        # same + delete postgres_data volume (nuclear reset)"
  exit 0
fi

dc() {
  if [[ -f "${ENV_FILE}" ]]; then
    docker compose --env-file "${ENV_FILE}" "$@"
  else
    echo "warning: ${ENV_FILE} not found; running docker compose without --env-file" >&2
    docker compose "$@"
  fi
}

if dc exec -T postgres pg_isready -U pricing_user -d pricing_copilot >/dev/null 2>&1; then
  echo "==> Dropping application tables (db_teardown.sql)..."
  dc exec -T postgres psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
    < "${ROOT}/scripts/db_teardown.sql"
else
  echo "==> Postgres container not running or not ready — skipping SQL teardown."
fi

echo "==> Stopping Compose stack (profile: demo)..."
dc --profile demo down --remove-orphans "$@"

echo "==> Done."
if [[ "${REMOVE_VOLUMES}" == true ]]; then
  echo "    Volumes were removed; run ./scripts/docker_up.sh to migrate, seed, and start again."
fi
