"""Google Earth Engine initialization and status reporting.

This is the single biggest technical dependency: nothing renders until GEE
auth succeeds. Initialization is intentionally non-fatal -- if credentials are
missing the server still boots and `GET /api/health` reports the problem, so
the failure is visible instead of crashing the process at import time.

Two auth paths are supported:
  1. Service account  -- set GEE_SERVICE_ACCOUNT_KEY (JSON key path) + GEE_PROJECT.
  2. Interactive OAuth -- run `earthengine authenticate` once; we use the
     stored credentials. Optionally set GEE_PROJECT.
"""
from __future__ import annotations

import json
import logging
from typing import Optional

import ee

from config import get_settings

logger = logging.getLogger("gee")

# Module-level state describing the most recent initialization attempt.
_initialized: bool = False
_init_error: Optional[str] = None
_auth_method: Optional[str] = None


def init_gee() -> bool:
    """Initialize Earth Engine. Returns True on success.

    Safe to call multiple times; subsequent calls are no-ops once initialized.
    Never raises -- failures are captured in module state for /api/health.
    """
    global _initialized, _init_error, _auth_method

    if _initialized:
        return True

    settings = get_settings()
    try:
        if settings.gee_service_account_key:
            # Service-account path. The key file's client_email identifies the SA.
            with open(settings.gee_service_account_key, "r", encoding="utf-8") as fh:
                key_data = json.load(fh)
            service_account = key_data.get("client_email")
            credentials = ee.ServiceAccountCredentials(
                service_account, settings.gee_service_account_key
            )
            ee.Initialize(
                credentials,
                project=settings.gee_project or key_data.get("project_id"),
            )
            _auth_method = "service_account"
        else:
            # Interactive credentials stored by `earthengine authenticate`.
            if settings.gee_project:
                ee.Initialize(project=settings.gee_project)
            else:
                ee.Initialize()
            _auth_method = "interactive"

        # Force a trivial server round-trip so we fail fast on bad creds.
        _ = ee.Number(1).getInfo()

        _initialized = True
        _init_error = None
        logger.info("Earth Engine initialized via %s", _auth_method)
        return True

    except FileNotFoundError:
        _init_error = (
            f"Service-account key not found at '{settings.gee_service_account_key}'. "
            "Check GEE_SERVICE_ACCOUNT_KEY in backend/.env."
        )
    except Exception as exc:  # noqa: BLE001 - report any GEE/auth failure
        _init_error = (
            f"{type(exc).__name__}: {exc}. "
            "Verify Earth Engine is enabled for your project and credentials are valid. "
            "See the GEE setup steps in the README."
        )

    _initialized = False
    logger.warning("Earth Engine initialization failed: %s", _init_error)
    return False


def gee_status() -> dict:
    """Status payload for the health endpoint."""
    settings = get_settings()
    return {
        "initialized": _initialized,
        "auth_method": _auth_method,
        "project": settings.gee_project or None,
        "error": _init_error,
    }


def require_gee() -> None:
    """Ensure GEE is ready; raise a clear error for request handlers if not."""
    if not _initialized and not init_gee():
        from fastapi import HTTPException

        raise HTTPException(
            status_code=503,
            detail={
                "message": "Google Earth Engine is not initialized.",
                "gee": gee_status(),
            },
        )
