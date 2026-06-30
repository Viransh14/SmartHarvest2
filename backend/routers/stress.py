"""Moisture-stress endpoints: stage-aware VCI classification + phenology."""
from __future__ import annotations

from typing import Optional

import ee
from fastapi import APIRouter, Query

from routers.deps import resolve_geometry
from schemas.region import AnalysisRequest
from services.cache import cached
from services.phenology import detect_phenology, stage_for_date
from services.stress_classifier import stress_image, vci_image
from services.tile_server import map_tile_url
from services.timeseries import region_series
from utils.color_maps import STRESS_PALETTE, stress_legend
from utils.constants import (
    GROWTH_STAGES,
    SEASONS,
    STAGE_LABELS,
    STRESS_LEVELS,
)

router = APIRouter(prefix="/api/stress", tags=["stress"])

_STRESS_BY_CODE = {0: "severe", 1: "moderate", 2: "mild", 3: "none"}
_STRESS_META = {s["key"]: s for s in STRESS_LEVELS}


def _detect_stage(geom, season: str, date: Optional[str]) -> str:
    series = region_series(geom, season, "NDVI")
    dates = [p["date"] for p in series if p["value"] is not None]
    vals = [p["value"] for p in series if p["value"] is not None]
    pheno = detect_phenology(dates, vals)
    target = date or SEASONS[season]["windows"][-1][1]
    return stage_for_date(pheno, target)


@cached("stress_geojson")
def _stress(label: str, bbox: tuple, season: str, stage: Optional[str]) -> dict:
    geom, _, _ = resolve_geometry(None, list(bbox)) if label == "custom" \
        else resolve_geometry(label, None)
    use_stage = stage or _detect_stage(geom, season, None)
    start, end = SEASONS[season]["windows"][-1]
    vci = vci_image(geom, start, end)
    codes = stress_image(vci, use_stage)
    vectors = codes.reduceToVectors(
        geometry=geom, scale=60, geometryType="polygon", labelProperty="stress_code",
        maxPixels=1e9, bestEffort=True,
    )
    vectors = vci.reduceRegions(
        collection=vectors, reducer=ee.Reducer.mean(), scale=60, tileScale=4,
    ).limit(1500)
    gj = vectors.getInfo()
    for feat in gj.get("features", []):
        props = feat["properties"]
        code = int(props.get("stress_code", 3))
        key = _STRESS_BY_CODE.get(code, "none")
        meta = _STRESS_META[key]
        props["stress_level"] = key
        props["stress_label"] = meta["label"]
        props["color"] = meta["color"]
        vci_v = props.pop("mean", None)
        props["vci"] = round(float(vci_v), 1) if vci_v is not None else None
    return {"geojson": gj, "stage": use_stage}


@router.post("")
def stress(req: AnalysisRequest) -> dict:
    """Stage-aware moisture-stress polygons (VCI-based)."""
    _, bbox, label = resolve_geometry(req.region_id, req.bbox)
    result = _stress(label, tuple(bbox), req.season, req.stage)
    return {
        "region": label, "season": req.season, "stage": result["stage"],
        "stage_label": STAGE_LABELS.get(result["stage"], result["stage"]),
        "legend": stress_legend(), "geojson": result["geojson"],
    }


@router.get("/stages")
def stages(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
) -> dict:
    """Detected phenological stages (SOS/peak/senescence/maturity) for the AOI."""
    geom, _, _ = resolve_geometry(region_id, None)
    series = region_series(geom, season, "NDVI")
    dates = [p["date"] for p in series if p["value"] is not None]
    vals = [p["value"] for p in series if p["value"] is not None]
    pheno = detect_phenology(dates, vals)
    return {
        "region": region_id, "season": season, "phenology": pheno,
        "stages": [{"key": s, "label": STAGE_LABELS[s]} for s in GROWTH_STAGES],
        "ndvi_series": series,
    }


@router.get("/tiles")
def stress_tiles(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
    stage: Optional[str] = Query(default=None),
) -> dict:
    """XYZ tile-URL template for the stress raster."""
    geom, _, _ = resolve_geometry(region_id, None)
    use_stage = stage or _detect_stage(geom, season, None)
    start, end = SEASONS[season]["windows"][-1]
    codes = stress_image(vci_image(geom, start, end), use_stage)
    vis = {"min": 0, "max": 3, "palette": list(reversed(STRESS_PALETTE))}
    return {"tile_url": map_tile_url(codes, vis), "legend": stress_legend(), "stage": use_stage}
