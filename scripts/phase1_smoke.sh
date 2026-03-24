#!/usr/bin/env bash
# Phase 1 smoke: Postgres up → schema present → seed → API /health → 200.
# Usage: from repo root, ./scripts/phase1_smoke.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${REPO_ROOT}/.env"

cd "${REPO_ROOT}"

docker compose up -d
# Wait for healthcheck
for _ in $(seq 1 30); do
  if docker compose exec -T postgres pg_isready -U pricing_user -d pricing_copilot >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

if ! docker compose exec -T postgres psql -U pricing_user -d pricing_copilot -tAc \
  "SELECT 1 FROM information_schema.tables WHERE table_schema='public' AND table_name='customers'" | grep -q 1; then
  echo "Applying initial schema…"
  docker compose exec -T postgres psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
    < "${REPO_ROOT}/scripts/migrations/001_initial_schema.sql"
fi

cd "${REPO_ROOT}/backend"
if [[ ! -f "${ENV_FILE}" ]]; then
  echo "error: ${ENV_FILE} not found (need DATABASE_URL for seed and settings)" >&2
  exit 1
fi

if ! uv run --env-file "${ENV_FILE}" python ../scripts/seed_db.py; then
  echo "hint: if you see 'role \"pricing_user\" does not exist', set DATABASE_URL to" >&2
  echo "  postgresql://pricing_user:pricing_pass@127.0.0.1:5433/pricing_copilot" >&2
  echo "  (Compose publishes Postgres on host port 5433; see docker-compose.yml.)" >&2
  exit 1
fi

uv run --env-file "${ENV_FILE}" uvicorn app.main:app --host 127.0.0.1 --port 8000 &
UVICORN_PID=$!
trap 'kill "${UVICORN_PID}" 2>/dev/null || true' EXIT

for _ in $(seq 1 30); do
  if curl -sf "http://127.0.0.1:8000/health" >/dev/null; then
    echo "Phase 1 smoke OK: GET /health returned success"
    exit 0
  fi
  sleep 1
done

echo "Phase 1 smoke FAILED: /health did not respond" >&2
exit 1
