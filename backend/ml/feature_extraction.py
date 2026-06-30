"""Build the multi-temporal feature stack used for crop classification.

For each season sub-window we add optical indices (NDVI/EVI/NDWI/LSWI) and SAR
features (VV/VH/VH_VV), renamed with a window suffix. We also append
season-long temporal NDVI statistics (mean/max/min/std). This stack is the
input to both the server-side GEE classifier and the scikit-learn model.
"""
from __future__ import annotations

import ee

from services.indices import add_sar_ratio
from services.sentinel1 import s1_composite
from services.sentinel2 import S2_COLLECTION, _mask_s2, s2_composite
from utils.constants import SEASONS

# Index bands kept from each optical composite.
_OPT_BANDS = ["NDVI", "EVI", "NDWI", "LSWI"]
_SAR_BANDS = ["VV", "VH", "VH_VV"]


def _ndvi_collection(geometry: "ee.Geometry", start: str, end: str) -> "ee.ImageCollection":
    return (
        ee.ImageCollection(S2_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start, end)
        .map(_mask_s2)
        .map(lambda i: i.normalizedDifference(["B8", "B4"]).rename("NDVI"))
    )


def build_feature_stack(geometry: "ee.Geometry", season: str) -> "ee.Image":
    """Return a single multi-band ee.Image of all temporal features."""
    cfg = SEASONS[season]
    windows = cfg["windows"]

    bands: list["ee.Image"] = []
    for idx, (w_start, w_end) in enumerate(windows):
        opt = s2_composite(geometry, w_start, w_end).select(_OPT_BANDS)
        opt = opt.rename([f"{b}_t{idx}" for b in _OPT_BANDS])
        bands.append(opt)

        sar = s1_composite(geometry, w_start, w_end).select(_SAR_BANDS)
        sar = sar.rename([f"{b}_t{idx}" for b in _SAR_BANDS])
        bands.append(sar)

    # Season-long NDVI temporal statistics.
    ndvi_col = _ndvi_collection(geometry, cfg["start"], cfg["end"])
    stats = ee.Image.cat([
        ndvi_col.mean().rename("NDVI_mean"),
        ndvi_col.max().rename("NDVI_max"),
        ndvi_col.min().rename("NDVI_min"),
        ndvi_col.reduce(ee.Reducer.stdDev()).rename("NDVI_std"),
    ])
    bands.append(stats)

    # unmask(0) so cloud-gap pixels get 0 instead of dropping entire rows
    # during sampleRegions. Kharif has heavy cloud cover; without this most
    # points are lost to null values in at least one window.
    return ee.Image.cat(bands).unmask(0).clip(geometry)


def feature_band_names(season: str) -> list[str]:
    """The ordered band names produced by build_feature_stack (for sklearn)."""
    cfg = SEASONS[season]
    names: list[str] = []
    for idx in range(len(cfg["windows"])):
        names += [f"{b}_t{idx}" for b in _OPT_BANDS]
        names += [f"{b}_t{idx}" for b in _SAR_BANDS]
    names += ["NDVI_mean", "NDVI_max", "NDVI_min", "NDVI_std"]
    return names
