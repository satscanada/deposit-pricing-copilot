# LiteLLM setup (manual) — Deposit Pricing Copilot

This project routes **all agent LLM calls** (Phase 4+) through **[LiteLLM](https://github.com/BerriAI/litellm)** so that:

- Your **Google AI Studio** key stays **on the LiteLLM process only** (not in every app env).
- You can **change models** by updating LiteLLM config and/or `LLM_MODEL` in `.env` without rotating keys in the backend.

Deterministic pricing and MCP servers do **not** use LiteLLM.

---

## What you configure

| Place | Purpose |
|--------|---------|
| **LiteLLM** (this doc) | Holds `GOOGLE_API_KEY`, listens on a port (e.g. `4000`), exposes OpenAI-compatible `/v1/...` |
| **Repo `.env`** | `LITELLM_BASE_URL`, `LITELLM_API_KEY`, `LLM_MODEL` — how the **backend / ADK** talks to LiteLLM |

See `.env.example` for variable names.

---

## Prerequisites

- Google AI Studio API key ([Google AI Studio](https://aistudio.google.com/apikey)).
- Docker (recommended) *or* Python `pip install litellm` for local CLI.
- For smoke tests: `curl` (optional: `./scripts/litellm_smoke.sh`).

---

## Option A — Docker (recommended for local dev)

Run LiteLLM’s published image. Set a **master key** for incoming requests (your backend will send this as `Authorization: Bearer ...`).

```bash
export GOOGLE_API_KEY="your-google-ai-studio-key"
export LITELLM_MASTER_KEY="sk-local-dev-only-change-me"

docker run --rm \
  -p 4000:4000 \
  -e GOOGLE_API_KEY \
  -e LITELLM_MASTER_KEY \
  ghcr.io/berriai/litellm:main-latest \
  --config /dev/null
```

If the image expects a config file, use a minimal **`litellm_config.yaml`** on the host and mount it:

```yaml
# litellm_config.yaml (example — paths may vary by LiteLLM version; check upstream docs)
model_list:
  - model_name: gemini-flash
    litellm_params:
      model: gemini/gemini-2.0-flash
      api_key: os.environ/GOOGLE_API_KEY

general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
```

```bash
docker run --rm \
  -p 4000:4000 \
  -e GOOGLE_API_KEY \
  -e LITELLM_MASTER_KEY \
  -v "$(pwd)/litellm_config.yaml:/app/config.yaml" \
  ghcr.io/berriai/litellm:main-latest \
  --config /app/config.yaml
```

**Important:** LiteLLM’s CLI and default config format evolve — if a flag fails, open **[LiteLLM docs — proxy](https://docs.litellm.ai/docs/proxy/docker)** and match your image version.

---

## Option B — `litellm` CLI (no Docker)

```bash
pip install 'litellm[proxy]'
export GOOGLE_API_KEY="your-key"
export LITELLM_MASTER_KEY="sk-local-dev-only"

# Example: start proxy (see litellm --help for current subcommands)
litellm --config /path/to/litellm_config.yaml
```

Bind to `0.0.0.0:4000` if you need LAN access.

---

## Backend `.env` (after LiteLLM is up)

Align with the **master key** and **model id** LiteLLM accepts:

```env
LITELLM_BASE_URL=http://127.0.0.1:4000/v1
LITELLM_API_KEY=sk-local-dev-only-change-me
LLM_MODEL=gemini/gemini-2.0-flash
```

- **`LITELLM_API_KEY`** must match **`LITELLM_MASTER_KEY`** on the proxy (unless you use virtual keys / team keys — advanced).
- **`LLM_MODEL`** must be a model string **LiteLLM can route** (often `gemini/<google-model-id>`). If you defined a `model_name` alias in config, use that alias instead.

---

## Verify with curl

Replace values with yours:

```bash
curl -sS http://127.0.0.1:4000/v1/chat/completions \
  -H "Authorization: Bearer sk-local-dev-only-change-me" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini/gemini-2.0-flash",
    "messages": [{"role": "user", "content": "Reply with exactly: ok"}],
    "max_tokens": 512
  }'
```

You should get JSON with a non-null `choices[0].message.content` for typical models.

**Reasoning-heavy models** (e.g. some Gemini preview / “thinking” setups) may report `completion_tokens` under `reasoning_tokens` first. With a **low** `max_tokens`, the reply can hit `finish_reason: "length"` with **`content: null`** even though LiteLLM and the provider are fine — **raise `max_tokens`** (the smoke script defaults to **512**; override with `LITELLM_SMOKE_MAX_TOKENS`).

Or from the repo root (loads `.env`; needs **Python 3** and `curl`):

```bash
./scripts/litellm_smoke.sh
# Optional: LITELLM_SMOKE_MAX_TOKENS=1024 ./scripts/litellm_smoke.sh
```

---

## Optional: add LiteLLM to `docker-compose.yml`

You can add a second service next to `postgres` so `docker compose up` starts DB + LiteLLM. Example skeleton (adjust image, command, and env to match current LiteLLM docs):

```yaml
  litellm:
    image: ghcr.io/berriai/litellm:main-latest
    ports:
      - "4000:4000"
    environment:
      GOOGLE_API_KEY: ${GOOGLE_API_KEY}
      LITELLM_MASTER_KEY: ${LITELLM_MASTER_KEY:-sk-local-dev-only}
    # volumes:
    #   - ./litellm_config.yaml:/app/config.yaml
    # command: ["--config", "/app/config.yaml"]
```

Use a **local** `.env` for compose variable substitution; do **not** commit real keys.

---

## Troubleshooting

| Symptom | Check |
|---------|--------|
| `401` from LiteLLM | `Authorization` header matches `LITELLM_MASTER_KEY` |
| `model not found` | `LLM_MODEL` matches a model LiteLLM knows (config / default router) |
| Gemini errors | `GOOGLE_API_KEY` valid; model id still available in AI Studio |
| Backend cannot reach proxy | URL uses host port (`127.0.0.1:4000` from host; use service name `litellm` from another container) |
| HTTP 200 but `content: null`, `reasoning_tokens` > 0 | Model spent `max_tokens` on reasoning; increase `max_tokens` or use `LITELLM_SMOKE_MAX_TOKENS` |

---

## Next step in this repo

After LiteLLM responds to the smoke test, continue **Phase 3A** in `STATUS.md` / `docs/DEVELOPMENT_PLAN.md` (wire `settings.py`, optional pytest, README cross-links).
