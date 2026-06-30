"""Region- and pixel-level time-series extraction from GEE.

Produces evenly-spaced NDVI/EVI/NDWI series over a season by compositing in
fixed-length steps, then reducing over the AOI (region mean) or at a point.
Used for phenology detection and the dashboard charts.
"""
from __future__ import annotations

from datetime import datetime, timedelta

import ee

from services.sentinel2 import _mask_s2, S2_COLLECTION
from utils.constants import SEASONS


def _steps(start: str, end: str, step_days: int):
    s = datetime.fromisoformat(start)
    e = datetime.fromisoformat(end)
    cur = s
    while cur < e:
        nxt = min(cur + timedelta(days=step_days), e)
        yield cur.date().isoformat(), nxt.date().isoformat()
        cur = nxt


def _index_col(geometry, start, end, index_band):
    def to_index(img):
        if index_band == "NDVI":
            return img.normalizedDifference(["B8", "B4"]).rename("v")
        if index_band == "NDWI":
            return img.normalizedDifference(["B8", "B11"]).rename("v")
        return img.normalizedDifference(["B8", "B4"]).rename("v")
    return (
        ee.ImageCollection(S2_COLLECTION)
        .filterBounds(geometry).filterDate(start, end).map(_mask_s2).map(to_index)
    )


def region_series(geometry, season: str, index_band: str = "NDVI",
                  step_days: int = 16, scale: int = 100) -> list[dict]:
    """Region-mean index value per time step over the season."""
    cfg = SEASONS[season]
    out: list[dict] = []
    for w_start, w_end in _steps(cfg["start"], cfg["end"], step_days):
        comp = _index_col(geometry, w_start, w_end, index_band).mean()
        val = comp.reduceRegion(
            reducer=ee.Reducer.mean(), geometry=geometry, scale=scale,
            maxPixels=1e9, bestEffort=True,
        ).get("v")
        v = ee.Number(val).getInfo() if val is not None else None
        out.append({"date": w_start, "value": round(v, 4) if v is not None else None})
    return out


def pixel_series(lon: float, lat: float, season: str, index_band: str = "NDVI",
                 step_days: int = 16) -> list[dict]:
    """Index value at a single point per time step (map click)."""
    point = ee.Geometry.Point([lon, lat])
    cfg = SEASONS[season]
    out: list[dict] = []
    for w_start, w_end in _steps(cfg["start"], cfg["end"], step_days):
        comp = _index_col(point, w_start, w_end, index_band).mean()
        val = comp.reduceRegion(
            reducer=ee.Reducer.first(), geometry=point, scale=10,
            maxPixels=1e6, bestEffort=True,
        ).get("v")
        v = ee.Number(val).getInfo() if val is not None else None
        out.append({"date": w_start, "value": round(v, 4) if v is not None else None})
    return out
