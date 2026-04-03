#!/usr/bin/env bash
# Stop all Compose services for this project (Postgres, API, frontend when demo profile was used).
# Does not drop database tables or remove volumes unless you pass docker compose flags (e.g. -v).
#
# Usage (from repo root):
#   ./scripts/docker_stop.sh
#   ./scripts/docker_stop.sh -v              # also remove named volumes (full Postgres data wipe)
#   ./scripts/docker_stop.sh --help
#
# Uses repo `.env` for `docker compose --env-file` when the file exists (matches docker_up.sh).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${ROOT}/.env"

cd "${ROOT}"

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "Usage: $0 [docker compose down options...]"
  echo "  Stops the stack (--profile demo included). Common extras:"
  echo "    -v, --volumes   Remove named volumes (deletes Postgres data)"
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

echo "==> Stopping Compose stack (profile: demo)..."
dc --profile demo down --remove-orphans "$@"

echo "==> Done."
