"""GeoJSON helpers and Earth Engine geometry conversions."""
from __future__ import annotations

from typing import Optional

import ee


def bbox_to_ee_geometry(bbox: list[float]) -> "ee.Geometry":
    """[west, south, east, north] -> ee.Geometry.Rectangle."""
    west, south, east, north = bbox
    return ee.Geometry.Rectangle([west, south, east, north])


def bbox_centroid(bbox: list[float]) -> tuple[float, float]:
    """Return (lon, lat) center of a bbox."""
    west, south, east, north = bbox
    return ((west + east) / 2.0, (south + north) / 2.0)


def feature_collection_to_geojson(fc: "ee.FeatureCollection") -> dict:
    """Materialize an ee.FeatureCollection into a GeoJSON dict (getInfo)."""
    return fc.getInfo()


def point_geometry(lon: float, lat: float) -> "ee.Geometry":
    return ee.Geometry.Point([lon, lat])


def empty_feature_collection() -> dict:
    return {"type": "FeatureCollection", "features": []}


def clamp_bbox(bbox: list[float], max_span: Optional[float] = None) -> list[float]:
    """Optionally clamp a bbox to a maximum span (degrees) to keep GEE fast."""
    if max_span is None:
        return bbox
    west, south, east, north = bbox
    if (east - west) > max_span:
        cx = (west + east) / 2
        west, east = cx - max_span / 2, cx + max_span / 2
    if (north - south) > max_span:
        cy = (south + north) / 2
        south, north = cy - max_span / 2, cy + max_span / 2
    return [west, south, east, north]
