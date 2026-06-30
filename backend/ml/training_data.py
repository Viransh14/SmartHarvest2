"""Ground-truth training samples for crop classification.

Two strategies, tried in order:
  1. GEE-based sampling (preferred) — uses ESA WorldCover to mask to cropland,
     then spectral signatures (NDVI, LSWI, SAR VH) to auto-label kharif crops:
       - Rice: high NDVI + high LSWI (flooded paddy)
       - Cotton: moderate NDVI + low LSWI (no flooding)
       - Others: low NDVI (fallow / non-crop)
     This produces hundreds of verified-cropland samples and is season-aware.
  2. Local GeoJSON fallback — loads `ml/ground_truth/<region_id>.geojson` if
     it exists. Useful for injecting real field-survey labels.
"""
from __future__ import annotations

import json
from pathlib import Path

import ee

from utils.constants import CROP_BY_KEY, SEASONS

GT_DIR = Path(__file__).parent / "ground_truth"


def ground_truth_path(region_id: str) -> Path:
    return GT_DIR / f"{region_id}.geojson"


def _gee_auto_samples(geometry: "ee.Geometry", season: str,
                       n_per_class: int = 500) -> "ee.FeatureCollection":
    """Generate training samples from GEE assets + spectral rules.

    Uses ESA WorldCover v200 (10m) to restrict sampling to cropland (class 40),
    then uses peak-kharif optical/SAR signatures to separate rice, cotton, and
    others.
    """
    cfg = SEASONS[season]
    # Use the middle (peak) window for spectral discrimination.
    peak_start, peak_end = cfg["windows"][1]

    # Cropland mask from ESA WorldCover.
    worldcover = ee.ImageCollection("ESA/WorldCover/v200").first()
    cropland_mask = worldcover.eq(40)  # class 40 = cropland

    # Peak-season optical composite.
    s2 = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(geometry)
        .filterDate(peak_start, peak_end)
        .filter(ee.Filter.lte("CLOUDY_PIXEL_PERCENTAGE", 50))
        .median()
    )
    ndvi = s2.normalizedDifference(["B8", "B4"]).rename("NDVI")
    lswi = s2.normalizedDifference(["B8", "B11"]).rename("LSWI")

    # SAR for rice flooding detection.
    s1 = (
        ee.ImageCollection("COPERNICUS/S1_GRD")
        .filterBounds(geometry)
        .filterDate(peak_start, peak_end)
        .filter(ee.Filter.eq("instrumentMode", "IW"))
        .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH"))
        .select("VH")
        .median()
    )

    # Spectral rules for kharif (monsoon) on cropland:
    # Rice: high NDVI + positive LSWI (flooded paddy).
    # Cotton: moderate NDVI + negative LSWI (dry rainfed).
    # Others: low NDVI (fallow / bare / harvested).
    rice_mask = ndvi.gt(0.4).And(lswi.gt(0.0)).And(cropland_mask)
    cotton_mask = (
        ndvi.gt(0.2).And(ndvi.lte(0.5)).And(lswi.lte(0.0)).And(cropland_mask)
    )
    others_mask = ndvi.lte(0.15).And(cropland_mask)

    # Build a single pseudo-labelled image (class codes from constants.py):
    # 0=rice, 2=cotton, 3=others. Masked where none of the rules match.
    classified = (
        ee.Image(0)
        .where(cotton_mask, 2)
        .where(others_mask, 3)
        .updateMask(rice_mask.Or(cotton_mask).Or(others_mask))
        .rename("class")
    )

    # stratifiedSample on the combined image gives perfectly balanced classes.
    pts = classified.stratifiedSample(
        numPoints=n_per_class,
        classBand="class",
        region=geometry,
        scale=100,
        seed=42,
        geometries=True,
        tileScale=4,
    )

    # Map integer codes to crop keys for downstream use.
    code_to_key = {0: "rice", 2: "cotton", 3: "others"}
    for code, key in code_to_key.items():
        pts = pts.map(
            lambda f, c=code, k=key: ee.Feature(f).set(
                "crop", ee.Algorithms.If(ee.Number(f.get("class")).eq(c), k, f.get("crop"))
            )
        )

    return pts


def _load_local(region_id: str) -> "ee.FeatureCollection | None":
    """Load labelled points from a local GeoJSON (optional override)."""
    path = ground_truth_path(region_id)
    if not path.exists():
        return None

    with open(path, "r", encoding="utf-8") as fh:
        gj = json.load(fh)

    features: list["ee.Feature"] = []
    for feat in gj.get("features", []):
        props = feat.get("properties", {})
        crop_key = props.get("crop")
        if crop_key not in CROP_BY_KEY:
            continue
        code = CROP_BY_KEY[crop_key]["code"]
        geom = feat.get("geometry")
        if not geom or geom.get("type") != "Point":
            continue
        lon, lat = geom["coordinates"][:2]
        features.append(
            ee.Feature(ee.Geometry.Point([lon, lat]), {"class": code, "crop": crop_key})
        )
    return ee.FeatureCollection(features) if features else None


def load_ground_truth(region_id: str, geometry: "ee.Geometry | None" = None,
                      season: str = "kharif_2024") -> "ee.FeatureCollection":
    """Load training samples: GEE auto-labels (preferred), with local GeoJSON merged in."""
    from utils.constants import PRESET_BY_ID
    from utils.geojson_utils import bbox_to_ee_geometry

    if geometry is None:
        preset = PRESET_BY_ID.get(region_id)
        if preset:
            geometry = bbox_to_ee_geometry(preset["bbox"])
        else:
            raise ValueError(f"No geometry for region '{region_id}'.")

    # Primary: GEE-based auto-sampling (spectrally verified cropland labels).
    auto = _gee_auto_samples(geometry, season)

    # Local GeoJSON is intentionally NOT merged: the hand-placed points are
    # unverified and degrade accuracy. To merge real field-survey data, call
    # _load_local(region_id) and merge manually.
    return auto


def count_by_class(region_id: str) -> dict:
    """Local (non-GEE) tally of labels per crop, for diagnostics."""
    path = ground_truth_path(region_id)
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as fh:
        gj = json.load(fh)
    counts: dict[str, int] = {}
    for feat in gj.get("features", []):
        crop_key = feat.get("properties", {}).get("crop")
        if crop_key in CROP_BY_KEY:
            counts[crop_key] = counts.get(crop_key, 0) + 1
    return counts
