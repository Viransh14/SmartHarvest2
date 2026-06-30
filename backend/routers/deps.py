"""Shared router helpers: resolve an AOI to an ee.Geometry + bbox."""
from __future__ import annotations

from typing import Optional

from fastapi import HTTPException

from services.gee_client import require_gee
from utils.constants import PRESET_BY_ID
from utils.geojson_utils import bbox_to_ee_geometry


def resolve_bbox(region_id: Optional[str], bbox: Optional[list[float]]) -> tuple[list[float], str]:
    """Return (bbox, label). bbox arg wins; else look up the preset region."""
    if bbox:
        if len(bbox) != 4:
            raise HTTPException(422, "bbox must be [west, south, east, north].")
        return bbox, "custom"
    if region_id:
        region = PRESET_BY_ID.get(region_id)
        if not region:
            raise HTTPException(404, f"Unknown region_id '{region_id}'.")
        return region["bbox"], region_id
    raise HTTPException(422, "Provide either region_id or bbox.")


def resolve_geometry(region_id: Optional[str], bbox: Optional[list[float]]):
    """Ensure GEE is ready and return (ee.Geometry, bbox, label)."""
    require_gee()
    resolved_bbox, label = resolve_bbox(region_id, bbox)
    return bbox_to_ee_geometry(resolved_bbox), resolved_bbox, label
