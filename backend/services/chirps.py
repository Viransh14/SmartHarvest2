"""CHIRPS daily rainfall accumulation.

CHIRPS provides daily precipitation (mm) at ~5 km. We sum over a window to
get total rainfall, then apply the effective-rainfall fraction in the water
balance.
"""
from __future__ import annotations

import ee

CHIRPS_COLLECTION = "UCSB-CHG/CHIRPS/DAILY"


def rainfall_total(geometry: "ee.Geometry", start: str, end: str) -> "ee.Image":
    """Total rainfall (mm) over the window."""
    col = (
        ee.ImageCollection(CHIRPS_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start, end)
        .select("precipitation")
    )
    return col.sum().clip(geometry).rename("rainfall")
