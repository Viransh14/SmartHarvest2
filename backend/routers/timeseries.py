"""Time-series and explainability endpoints."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Query

from routers.deps import resolve_geometry
from services.cache import cached
from services.explain import explain_point
from services.gee_client import require_gee
from services.timeseries import pixel_series, region_series

router = APIRouter(prefix="/api", tags=["timeseries"])


@cached("ts_region")
def _region(label: str, bbox: tuple, season: str, index_band: str) -> list:
    geom, _, _ = resolve_geometry(None, list(bbox)) if label == "custom" \
        else resolve_geometry(label, None)
    return region_series(geom, season, index_band)


@router.get("/timeseries/ndvi")
def timeseries_ndvi(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
) -> dict:
    _, bbox, label = resolve_geometry(region_id, None)
    return {"region": region_id, "season": season, "index": "NDVI",
            "series": _region(label, tuple(bbox), season, "NDVI")}


@router.get("/timeseries/stress")
def timeseries_stress(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
) -> dict:
    """NDWI series as a moisture/stress proxy over the season."""
    _, bbox, label = resolve_geometry(region_id, None)
    return {"region": region_id, "season": season, "index": "NDWI",
            "series": _region(label, tuple(bbox), season, "NDWI")}


@router.get("/timeseries/pixel")
def timeseries_pixel(
    lat: float = Query(...),
    lon: float = Query(...),
    season: str = Query(default="kharif_2024"),
    index: str = Query(default="NDVI"),
) -> dict:
    require_gee()
    return {"lat": lat, "lon": lon, "season": season, "index": index,
            "series": pixel_series(lon, lat, season, index)}


@router.get("/explain")
def explain(
    lat: float = Query(...),
    lon: float = Query(...),
    season: str = Query(default="kharif_2024"),
    crop: Optional[str] = Query(default=None),
    stage: str = Query(default="mid"),
    date: Optional[str] = Query(default=None),
) -> dict:
    """The 'Why?' reasoning cascade behind a field's stress/advisory verdict."""
    require_gee()
    return explain_point(lon, lat, season, crop, stage, date)
