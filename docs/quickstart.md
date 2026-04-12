# Quickstart — run, stop, clean

Minimal guide for the **Docker + full stack** path (`postgres`, `api`, `frontend`). For LiteLLM, local dev without Docker, and pytest, see the root **`README.md`**.

## Prerequisites

- **Docker** and **Docker Compose**
- **uv** (Python) — required for the seed step inside `docker_up.sh`
- Repo **`.env`** — copy from `.env.example` and set at least **`DATABASE_URL`** (host access uses port **5433**)

```bash
cp .env.example .env
# Edit DATABASE_URL if needed (default uses localhost:5433)
```

For **explainability** (LLM) when the API runs **in Docker**, set **`LITELLM_BASE_URL`** to reach LiteLLM on your machine, e.g. `http://host.docker.internal:4000/v1` — not `http://127.0.0.1:4000` (that is the container itself).

---

## Start (migrate, seed, UI + API)

From the **repository root**:

```bash
./scripts/docker_up.sh
```

This will:

1. Start **Postgres** and wait until it is healthy  
2. Apply **`scripts/migrations/001_initial_schema.sql`**  
3. Seed personas **C001–C005** (`uv run --env-file .env …/seed_db.py`)  
4. Build and start **`demo`** profile services: **API** (:8000) and **frontend** (:8080)

Compose always uses **`docker compose --env-file .env`** so **`LITELLM_*`** / **`LLM_MODEL`** match your file.

**Postgres only** (no API/UI containers):

```bash
./scripts/docker_up.sh --postgres-only
```

---

## Test

| What | URL / command |
|------|----------------|
| Product UI | [http://localhost:8080](http://localhost:8080) |
| API health | [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) |
| Sample pricing call | `curl -sS -X POST http://127.0.0.1:8000/api/v1/pricing/recommend -H 'Content-Type: application/json' -d '{"customer_id":"C005","product":"TD_1Y","tenor_months":12,"deposit_amount":100000}'` |

The UI defaults to persona **C005**; you should see **ELITE** tier when the DB is seeded.

---

## Stop (containers only)

Stops **postgres**, **api**, and **frontend** for this Compose project. **Does not** drop tables or delete the Postgres volume.

```bash
./scripts/docker_stop.sh
```

Any extra arguments are passed to **`docker compose down`** (e.g. **`-v`** to remove volumes — same as full data wipe).

---

## Stop + database cleanup

Runs **`scripts/db_teardown.sql`** (drops **`customers`**, **`customer_signals`**, **`pricing_audit`**) **while Postgres is still up**, then stops the stack.

```bash
./scripts/docker_cleanup.sh
```

**Nuclear reset** (drop tables, stop containers, **delete** the **`postgres_data` volume** — you must migrate + seed again on next start):

```bash
./scripts/docker_cleanup.sh -v
```

---

## Script map

| Script | Purpose |
|--------|---------|
| **`scripts/docker_up.sh`** | Up + migrate + seed + demo stack; uses `.env` |
| **`scripts/docker_stop.sh`** | `docker compose --profile demo down` |
| **`scripts/docker_cleanup.sh`** | SQL teardown + `down` (optional **`-v`**) |
| **`scripts/compose_demo.sh`** | Alias → `docker_up.sh` |
| **`scripts/db_teardown.sh`** | Only SQL teardown (Postgres must be running) |

---

## Fresh start after `-v`

```bash
./scripts/docker_cleanup.sh -v
./scripts/docker_up.sh
```

---

## Local UI without Docker stack

Run Postgres via Compose or locally, **FastAPI** on the host (`./scripts/run_api.sh`), then:

```bash
cd frontend && npm install && npm run dev
```

Vite proxies **`/api`** to **127.0.0.1:8000**. See **`frontend/README.md`**.
