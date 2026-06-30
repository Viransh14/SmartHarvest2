"""Sentinel-2 surface-reflectance compositing and index generation.

Cloud masking uses the Scene Classification Layer (SCL) plus the QA60 cirrus/
cloud bits. Composites are median over a date window to suppress residual
cloud and produce analysis-ready imagery.
"""
from __future__ import annotations

import ee

from services.indices import add_optical_indices

S2_COLLECTION = "COPERNICUS/S2_SR_HARMONIZED"

# SCL classes to drop: 3=cloud shadow, 8=cloud medium, 9=cloud high,
# 10=thin cirrus, 11=snow.
_SCL_BAD = [3, 8, 9, 10, 11]


def _mask_s2(img: "ee.Image") -> "ee.Image":
    scl = img.select("SCL")
    mask = ee.Image.constant(1)
    for cls in _SCL_BAD:
        mask = mask.And(scl.neq(cls))
    # QA60: bit 10 = opaque cloud, bit 11 = cirrus.
    qa = img.select("QA60")
    cloud_bit = 1 << 10
    cirrus_bit = 1 << 11
    qa_mask = qa.bitwiseAnd(cloud_bit).eq(0).And(qa.bitwiseAnd(cirrus_bit).eq(0))
    return img.updateMask(mask).updateMask(qa_mask)


def s2_composite(geometry: "ee.Geometry", start: str, end: str,
                 max_cloud: float = 60.0) -> "ee.Image":
    """Cloud-masked median composite with optical indices added.

    Returns an image with bands B2,B3,B4,B8,B11 plus NDVI,EVI,NDWI,LSWI.
    """
    col = (
        ee.ImageCollection(S2_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start, end)
        .filter(ee.Filter.lte("CLOUDY_PIXEL_PERCENTAGE", max_cloud))
        .map(_mask_s2)
    )
    composite = col.median().clip(geometry)
    return add_optical_indices(composite)


def s2_index_image(geometry: "ee.Geometry", start: str, end: str,
                   index: str = "NDVI") -> "ee.Image":
    """Single-band index image for a window (used for tiles / time-series)."""
    return s2_composite(geometry, start, end).select(index)
