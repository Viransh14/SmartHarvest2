"""Region endpoints: preset AOIs and custom AOI validation."""
from __future__ import annotations

from fastapi import APIRouter

from schemas.region import CustomRegion
from utils.constants import PRESET_REGIONS, SEASONS
from utils.geojson_utils import bbox_centroid

router = APIRouter(prefix="/api/regions", tags=["regions"])


@router.get("/presets")
def list_presets() -> dict:
    """Preset command areas plus their centroids and available seasons."""
    regions = []
    for r in PRESET_REGIONS:
        lon, lat = bbox_centroid(r["bbox"])
        regions.append({**r, "center": {"lon": lon, "lat": lat}})
    seasons = [{"id": k, **{kk: vv for kk, vv in v.items() if kk != "windows"}}
               for k, v in SEASONS.items()]
    return {"regions": regions, "seasons": seasons}


@router.post("/custom")
def custom_region(region: CustomRegion) -> dict:
    """Validate a custom AOI bbox and echo back its centroid."""
    west, south, east, north = region.bbox
    if west >= east or south >= north:
        return {"valid": False, "error": "bbox must be [west, south, east, north] with west<east, south<north."}
    lon, lat = bbox_centroid(region.bbox)
    return {"valid": True, "name": region.name, "bbox": region.bbox,
            "center": {"lon": lon, "lat": lat}}
