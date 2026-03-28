"""FastAPI application entry (Phase 1 skeleton)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.pricing import router as pricing_v1_router
from app.core.settings import get_settings


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Load `.env`-backed settings once at startup so misconfiguration fails early."""
    get_settings()
    yield


app = FastAPI(
    title="Deposit Pricing Copilot API",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(pricing_v1_router, prefix="/api/v1/pricing")


@app.get("/health")
async def health() -> dict[str, str]:
    """Liveness probe; does not check PostgreSQL (see Phase 4+ for readiness)."""
    return {"status": "ok"}
