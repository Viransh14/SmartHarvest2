"""Moisture-stress indices and stage-aware classification.

VCI (Vegetation Condition Index) normalizes current NDVI against the
historical NDVI range for the same pixel/season:

    VCI = (NDVI - NDVI_min) / (NDVI_max - NDVI_min) * 100

A multi-year Sentinel-2 collection supplies the historical min/max. SMI
(Soil Moisture Index) is approximated from Sentinel-1 VH backscatter, which
correlates with surface soil moisture. Stress class thresholds shift per
growth stage (see STAGE_VCI_OFFSET).
"""
from __future__ import annotations

import ee

from services.sentinel2 import S2_COLLECTION, _mask_s2
from utils.constants import STAGE_VCI_OFFSET, STRESS_LEVELS


def vci_image(geometry: "ee.Geometry", start: str, end: str,
              hist_years: int = 5) -> "ee.Image":
    """VCI (0-100) for the target window vs a multi-year NDVI baseline.

    The baseline uses the same month-of-year window across `hist_years` prior
    years so the comparison is phenologically fair.
    """
    target = (
        ee.ImageCollection(S2_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start, end)
        .map(_mask_s2)
        .median()
        .normalizedDifference(["B8", "B4"])
        .rename("NDVI")
    )

    start_doy = ee.Date(start)
    end_doy = ee.Date(end)
    # Build a historical collection spanning the same day-of-year window.
    hist = (
        ee.ImageCollection(S2_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start_doy.advance(-hist_years, "year"), end_doy)
        .filter(ee.Filter.calendarRange(
            start_doy.get("month"), end_doy.get("month"), "month"))
        .map(_mask_s2)
        .map(lambda i: i.normalizedDifference(["B8", "B4"]).rename("NDVI"))
    )

    ndvi_min = hist.min()
    ndvi_max = hist.max()
    vci = (
        target.subtract(ndvi_min)
        .divide(ndvi_max.subtract(ndvi_min).max(ee.Image.constant(1e-6)))
        .multiply(100)
        .clamp(0, 100)
        .rename("VCI")
    )
    return vci.clip(geometry)


def smi_from_sar(vh_image: "ee.Image", geometry: "ee.Geometry") -> "ee.Image":
    """Approximate Soil Moisture Index (0-100) from VH backscatter (dB).

    VH is normalized across the AOI's observed range as a relative wetness
    proxy -- higher VH (less negative dB) ~ wetter surface.
    """
    vh = vh_image.select("VH")
    stats = vh.reduceRegion(
        reducer=ee.Reducer.minMax(), geometry=geometry, scale=30,
        maxPixels=1e9, bestEffort=True,
    )
    vmin = ee.Number(stats.get("VH_min"))
    vmax = ee.Number(stats.get("VH_max"))
    smi = (
        vh.subtract(vmin)
        .divide(vmax.subtract(vmin).max(1e-6))
        .multiply(100)
        .clamp(0, 100)
        .rename("SMI")
    )
    return smi.clip(geometry)


def stress_image(vci: "ee.Image", stage: str = "mid") -> "ee.Image":
    """Classify VCI into stress codes (0=severe .. 3=none), stage-adjusted.

    The stage offset is added to VCI before thresholding: a positive offset
    (mid-season) makes the crop read as more stressed for the same VCI.
    """
    # Subtract the offset: a positive offset (mid-season) lowers effective VCI
    # so the crop reads as MORE stressed; a negative offset (late) relaxes it.
    offset = STAGE_VCI_OFFSET.get(stage, 0.0)
    adj = vci.subtract(offset)
    # STRESS_LEVELS ordered none(60)->severe(0); build code image.
    # code: severe=0, moderate=1, mild=2, none=3
    code = (
        ee.Image(0)
        .where(adj.gte(20), 1)
        .where(adj.gte(40), 2)
        .where(adj.gte(60), 3)
        .rename("stress")
    )
    return code.updateMask(vci.mask())


def classify_vci_value(vci: float, stage: str = "mid") -> dict:
    """Python-side classification for a single VCI value (explainability)."""
    adj = vci - STAGE_VCI_OFFSET.get(stage, 0.0)
    for level in STRESS_LEVELS:  # ordered none->severe by vci_min desc
        if adj >= level["vci_min"]:
            return {"key": level["key"], "label": level["label"], "color": level["color"]}
    last = STRESS_LEVELS[-1]
    return {"key": last["key"], "label": last["label"], "color": last["color"]}
