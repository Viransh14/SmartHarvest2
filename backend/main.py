"""FastAPI entrypoint for the BAH 2026 crop / stress / irrigation backend."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routers import classification, irrigation, region, stress, timeseries
from services.cache import cache_stats, clear_cache
from services.gee_client import gee_status, init_gee

logging.basicConfig(level=logging.INFO)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Attempt GEE init at startup; failures are non-fatal (surfaced at /health).
    init_gee()
    yield


app = FastAPI(
    title="BAH 2026 — Crop / Moisture Stress / Irrigation Advisory API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (region, classification, stress, irrigation, timeseries):
    app.include_router(r.router)


@app.get("/api/health", tags=["health"])
def health() -> dict:
    """Health check; reports GEE init status so auth failures are visible."""
    gee = gee_status()
    return {
        "status": "ok",
        "gee": "ok" if gee["initialized"] else "unavailable",
        "gee_detail": gee,
        "cache": cache_stats(),
    }


@app.post("/api/cache/clear", tags=["health"])
def clear() -> dict:
    """Flush the on-disk computation cache."""
    removed = clear_cache()
    return {"cleared": removed}


@app.get("/", tags=["health"])
def root() -> dict:
    return {"service": "bah2026-backend", "docs": "/docs", "health": "/api/health"}
