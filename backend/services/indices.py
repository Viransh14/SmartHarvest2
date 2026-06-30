"""Spectral and SAR index computations as reusable ee.Image transforms.

Optical indices assume Sentinel-2 SR band names (B2 blue, B3 green, B4 red,
B8 NIR, B11 SWIR1). SAR features assume Sentinel-1 GRD (VV, VH in dB).
"""
from __future__ import annotations

import ee


# --- Optical (Sentinel-2) ---------------------------------------------------
def add_ndvi(img: "ee.Image") -> "ee.Image":
    """NDVI = (NIR - Red) / (NIR + Red). Vegetation vigour."""
    ndvi = img.normalizedDifference(["B8", "B4"]).rename("NDVI")
    return img.addBands(ndvi)


def add_evi(img: "ee.Image") -> "ee.Image":
    """EVI: enhanced vegetation index, less saturation in dense canopy."""
    evi = img.expression(
        "2.5 * ((NIR - RED) / (NIR + 6 * RED - 7.5 * BLUE + 1))",
        {
            "NIR": img.select("B8").divide(10000),
            "RED": img.select("B4").divide(10000),
            "BLUE": img.select("B2").divide(10000),
        },
    ).rename("EVI")
    return img.addBands(evi)


def add_ndwi(img: "ee.Image") -> "ee.Image":
    """NDWI (Gao) = (NIR - SWIR1) / (NIR + SWIR1). Canopy water content."""
    ndwi = img.normalizedDifference(["B8", "B11"]).rename("NDWI")
    return img.addBands(ndwi)


def add_lswi(img: "ee.Image") -> "ee.Image":
    """LSWI = (NIR - SWIR1) / (NIR + SWIR1). Surface water / flooding (rice)."""
    lswi = img.normalizedDifference(["B8", "B11"]).rename("LSWI")
    return img.addBands(lswi)


def add_optical_indices(img: "ee.Image") -> "ee.Image":
    """Add NDVI, EVI, NDWI, LSWI in one pass."""
    return add_lswi(add_ndwi(add_evi(add_ndvi(img))))


# --- SAR (Sentinel-1) -------------------------------------------------------
def add_sar_ratio(img: "ee.Image") -> "ee.Image":
    """VH/VV ratio (in dB this is VH - VV). Structure & moisture sensitivity."""
    ratio = img.select("VH").subtract(img.select("VV")).rename("VH_VV")
    return img.addBands(ratio)
