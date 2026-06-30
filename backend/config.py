"""Application settings, loaded from environment / .env."""
from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Runtime configuration. Read once at import via get_settings()."""

    def __init__(self) -> None:
        self.gee_service_account_key: str = os.getenv("GEE_SERVICE_ACCOUNT_KEY", "").strip()
        self.gee_project: str = os.getenv("GEE_PROJECT", "").strip()
        self.cors_origins: list[str] = [
            o.strip()
            for o in os.getenv(
                "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
            ).split(",")
            if o.strip()
        ]
        self.cache_dir: str = os.getenv("CACHE_DIR", ".cache")
        self.cache_disabled: bool = os.getenv("CACHE_DISABLED", "0") == "1"


@lru_cache
def get_settings() -> Settings:
    return Settings()
