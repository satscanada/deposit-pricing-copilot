#!/usr/bin/env bash
# Smoke test: OpenAI-compatible chat completion via LiteLLM (reads repo .env).
# Prerequisites: LiteLLM running; LITELLM_BASE_URL, LITELLM_API_KEY, LLM_MODEL in .env
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="$ROOT/.env"
if [[ ! -f "$ENV_FILE" ]]; then
  echo "Missing $ENV_FILE — copy from .env.example and set LITELLM_* + LLM_MODEL." >&2
  exit 1
fi

set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

: "${LITELLM_BASE_URL:?Set LITELLM_BASE_URL in .env (e.g. http://127.0.0.1:4000/v1)}"
: "${LITELLM_API_KEY:?Set LITELLM_API_KEY in .env (match LiteLLM master key)}"
: "${LLM_MODEL:?Set LLM_MODEL in .env (e.g. gemini/gemini-2.0-flash)}"

URL="${LITELLM_BASE_URL%/}/chat/completions"
# Reasoning-heavy models (e.g. some Gemini previews) can burn budget before text; override if needed.
MAX_TOKENS="${LITELLM_SMOKE_MAX_TOKENS:-512}"
echo "POST $URL model=$LLM_MODEL max_tokens=$MAX_TOKENS" >&2

BODY="$(LLM_MODEL="$LLM_MODEL" MAX_TOKENS="$MAX_TOKENS" python3 -c '
import json, os
print(json.dumps({
    "model": os.environ["LLM_MODEL"],
    "messages": [{"role": "user", "content": "Reply with exactly: ok"}],
    "max_tokens": int(os.environ["MAX_TOKENS"]),
}))
')"

RESP="$(curl -sS -w "\n%{http_code}" "$URL" \
  -H "Authorization: Bearer ${LITELLM_API_KEY}" \
  -H "Content-Type: application/json" \
  -d "$BODY")"

CODE="$(echo "$RESP" | tail -n1)"
JSON="$(echo "$RESP" | sed '$d')"
echo "$JSON" | python3 -m json.tool 2>/dev/null || echo "$JSON"
if [[ "$CODE" != "200" ]]; then
  echo "HTTP $CODE" >&2
  exit 1
fi
