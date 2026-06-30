"""MODIS evapotranspiration: reference ET0 and actual ET.

ET0 (reference) drives ETc = Kc * ET0. Actual ET (MOD16) is an OPTIONAL
refinement to the water deficit -- the baseline deficit only needs ET0
(via ETc) and rainfall, so a slow/missing MOD16 source never blocks the
prototype (see water_balance.py).

MOD16A2 reports 8-day ET / PET in units of 0.1 mm; scale factor 0.1.
"""
from __future__ import annotations

import ee

MOD16_COLLECTION = "MODIS/061/MOD16A2"
_SCALE = 0.1  # 0.1 mm -> mm


def _sum_over_window(geometry: "ee.Geometry", start: str, end: str,
                     band: str) -> "ee.Image":
    col = (
        ee.ImageCollection(MOD16_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start, end)
        .select(band)
    )
    # Sum the 8-day composites in the window, then scale to mm.
    return col.sum().multiply(_SCALE).clip(geometry).rename(band)


def reference_et0(geometry: "ee.Geometry", start: str, end: str) -> "ee.Image":
    """Reference ET (mm) for the window, from MOD16 PET band."""
    return _sum_over_window(geometry, start, end, "PET").rename("ET0")


def actual_et(geometry: "ee.Geometry", start: str, end: str) -> "ee.Image":
    """Actual ET (mm) for the window, from MOD16 ET band."""
    return _sum_over_window(geometry, start, end, "ET").rename("ET_actual")
