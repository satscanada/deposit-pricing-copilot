#!/usr/bin/env bash
# Bring up Docker (Postgres + optional demo stack), run DB migration, seed personas.
# Loads repo `.env` for Compose variable substitution (LITELLM_*, LLM_MODEL, etc.) and for seeding.
#
# Usage (from repo root):
#   ./scripts/docker_up.sh              # Postgres + migrate + seed + demo profile (API + UI)
#   ./scripts/docker_up.sh --postgres-only   # Only Postgres + migrate + seed (no API/UI containers)
#
# Requires: Docker; **uv** on the host for `seed_db.py`. Copy `.env.example` → `.env` first.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${ROOT}/.env"

POSTGRES_ONLY=false
for arg in "$@"; do
  case "${arg}" in
    --postgres-only) POSTGRES_ONLY=true ;;
    -h|--help)
      echo "Usage: $0 [--postgres-only]"
      echo "  Default: postgres + migration + seed + docker compose --profile demo (API :8000, UI :8080)"
      echo "  --postgres-only: postgres + migration + seed only"
      exit 0
      ;;
  esac
done

cd "${ROOT}"

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "error: ${ENV_FILE} not found." >&2
  echo "       cp .env.example .env  # then edit DATABASE_URL (use localhost:5433 for host tools)" >&2
  exit 1
fi

# All compose commands use repo .env so ${LITELLM_BASE_URL} etc. reach the api service.
dc() {
  docker compose --env-file "${ENV_FILE}" "$@"
}

echo "==> Using env file: ${ENV_FILE}"

echo "==> Starting Postgres..."
dc up -d postgres

echo "==> Waiting for Postgres to be healthy..."
until dc exec -T postgres pg_isready -U pricing_user -d pricing_copilot >/dev/null 2>&1; do
  sleep 1
done

echo "==> Applying migration (idempotent if already applied)..."
dc exec -T postgres psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
  < "${ROOT}/scripts/migrations/001_initial_schema.sql"

echo "==> Seeding personas C001–C005 (host → localhost:5433)..."
(cd "${ROOT}/backend" && uv run --env-file "${ENV_FILE}" python "${ROOT}/scripts/seed_db.py")

if [[ "${POSTGRES_ONLY}" == true ]]; then
  echo ""
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo "  Postgres is up (host port 5433). Migration + seed complete."
  echo "  DATABASE_URL for local tools: postgresql://pricing_user:pricing_pass@localhost:5433/pricing_copilot"
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  exit 0
fi

echo "==> Building & starting API + frontend (compose profile: demo)..."
dc --profile demo up -d --build

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Ready to test"
echo ""
echo "  Product UI (nginx → API):  http://localhost:8080"
echo "  FastAPI health:            http://127.0.0.1:8000/health"
echo "  Pricing API (example):     curl -sS -X POST http://127.0.0.1:8000/api/v1/pricing/recommend \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"customer_id\":\"C005\",\"product\":\"TD_1Y\",\"tenor_months\":12,\"deposit_amount\":100000}'"
echo ""
echo "  LiteLLM from API container: use host.docker.internal in LITELLM_BASE_URL (see .env.example)."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
