"""File-based computation cache (diskcache).

GEE calls can take 30s+. We wrap expensive service functions so repeated
requests for the same (region, date, layer) return instantly. A simple on-disk
cache is plenty for a hackathon -- no Redis required.
"""
from __future__ import annotations

import functools
import hashlib
import json
from typing import Any, Callable

from diskcache import Cache

from config import get_settings

_settings = get_settings()
_cache = Cache(_settings.cache_dir)


def _make_key(prefix: str, args: tuple, kwargs: dict) -> str:
    payload = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
    digest = hashlib.sha256(payload.encode()).hexdigest()[:16]
    return f"{prefix}:{digest}"


def cached(prefix: str, expire: int | None = None) -> Callable:
    """Decorator: cache a function's JSON-serializable return value on disk.

    Honors CACHE_DISABLED for development. The cache key is derived from the
    function arguments, so callers must pass JSON-serializable args.
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if _settings.cache_disabled:
                return func(*args, **kwargs)
            key = _make_key(prefix, args, kwargs)
            hit = _cache.get(key, default=None)
            if hit is not None:
                return hit
            result = func(*args, **kwargs)
            _cache.set(key, result, expire=expire)
            return result

        return wrapper

    return decorator


def clear_cache() -> int:
    """Empty the cache; returns number of items removed."""
    return _cache.clear()


def cache_stats() -> dict:
    return {"size": len(_cache), "directory": _settings.cache_dir, "disabled": _settings.cache_disabled}
