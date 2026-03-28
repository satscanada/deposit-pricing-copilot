#!/usr/bin/env bash
# Phase 4.9: curl smoke for POST /api/v1/pricing/recommend (C004 → PLATINUM + trace).
# Prerequisites: uvicorn running with repo .env (Postgres + LiteLLM).
set -euo pipefail

BASE_URL="${PRICING_API_BASE_URL:-http://127.0.0.1:8000}"
BODY='{"customer_id":"C004","product":"TD_1Y","tenor_months":12,"deposit_amount":"100000"}'

echo "POST ${BASE_URL}/api/v1/pricing/recommend" >&2
RESP="$(curl -sS -w "\n%{http_code}" -X POST "${BASE_URL}/api/v1/pricing/recommend" \
  -H "Content-Type: application/json" \
  -d "${BODY}")"
CODE="$(echo "$RESP" | tail -n1)"
JSON="$(echo "$RESP" | sed '$d')"
echo "$JSON" | python3 -m json.tool 2>/dev/null || echo "$JSON"
if [[ "$CODE" != "200" ]]; then
  echo "HTTP $CODE" >&2
  exit 1
fi

echo "$JSON" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d.get("spread_tier") == "PLATINUM", d.get("spread_tier")
assert isinstance(d.get("trace"), list) and len(d["trace"]) > 0
print("OK: C004 PLATINUM with non-empty trace")
'
