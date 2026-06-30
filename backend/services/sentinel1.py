"""Sentinel-1 SAR (GRD) preprocessing and backscatter feature generation.

GRD products in GEE are already terrain-corrected and in dB. We filter to
the IW mode with both VV and VH, optionally apply a focal-median speckle
filter (a pragmatic stand-in for Refined Lee), and add the VH/VV ratio.
"""
from __future__ import annotations

import ee

from services.indices import add_sar_ratio

S1_COLLECTION = "COPERNICUS/S1_GRD"


def _speckle_filter(img: "ee.Image", radius_m: int = 50) -> "ee.Image":
    """Focal-median speckle reduction on VV/VH, preserving other bands."""
    smoothed = img.select(["VV", "VH"]).focalMedian(
        radius=radius_m, units="meters"
    ).rename(["VV", "VH"])
    return img.addBands(smoothed, overwrite=True)


def s1_composite(geometry: "ee.Geometry", start: str, end: str,
                 orbit: str = "DESCENDING", speckle: bool = True) -> "ee.Image":
    """Median VV/VH composite with VH/VV ratio added.

    Returns an image with bands VV, VH, VH_VV.
    """
    col = (
        ee.ImageCollection(S1_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start, end)
        .filter(ee.Filter.eq("instrumentMode", "IW"))
        .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VV"))
        .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH"))
        .filter(ee.Filter.eq("orbitProperties_pass", orbit))
        .select(["VV", "VH"])
    )
    if speckle:
        col = col.map(_speckle_filter)
    composite = col.median().clip(geometry)
    return add_sar_ratio(composite)
