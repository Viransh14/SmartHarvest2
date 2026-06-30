"""Irrigation advisory endpoints: 8-day water deficit + advisory maps."""
from __future__ import annotations

from typing import Optional

import ee
from fastapi import APIRouter, Query

from routers.deps import resolve_geometry
from schemas.region import AnalysisRequest
from services.cache import cached
from services.chirps import rainfall_total
from services.modis_et import actual_et, reference_et0
from services.phenology import detect_phenology, stage_for_date
from services.tile_server import map_tile_url
from services.timeseries import region_series
from services.water_balance import advisory_for_deficit, water_deficit
from utils.color_maps import ADVISORY_PALETTE, advisory_legend
from utils.constants import ADVISORY_BINS, SEASONS, STAGE_LABELS

router = APIRouter(prefix="/api/irrigation", tags=["irrigation"])


def _region_means(geom, start, end, with_actual_et: bool):
    """AOI-mean ET0, rainfall, and (optionally) actual ET in mm."""
    et0 = reference_et0(geom, start, end).reduceRegion(
        ee.Reducer.mean(), geom, 500, maxPixels=1e9, bestEffort=True).get("ET0")
    rain = rainfall_total(geom, start, end).reduceRegion(
        ee.Reducer.mean(), geom, 5000, maxPixels=1e9, bestEffort=True).get("rainfall")
    result = {
        "et0": ee.Number(et0).getInfo() if et0 is not None else 0.0,
        "rain": ee.Number(rain).getInfo() if rain is not None else 0.0,
        "aet": None,
    }
    if with_actual_et:
        aet = actual_et(geom, start, end).reduceRegion(
            ee.Reducer.mean(), geom, 500, maxPixels=1e9, bestEffort=True).get("ET_actual")
        result["aet"] = ee.Number(aet).getInfo() if aet is not None else None
    return result


def _detect_stage(geom, season):
    series = region_series(geom, season, "NDVI")
    dates = [p["date"] for p in series if p["value"] is not None]
    vals = [p["value"] for p in series if p["value"] is not None]
    pheno = detect_phenology(dates, vals)
    return stage_for_date(pheno, SEASONS[season]["windows"][-1][1])


@cached("irrigation_advisory")
def _advisory(label: str, bbox: tuple, season: str, crop: str,
              use_actual_et: bool) -> dict:
    geom, _, _ = resolve_geometry(None, list(bbox)) if label == "custom" \
        else resolve_geometry(label, None)
    start, end = SEASONS[season]["windows"][-1]
    stage = _detect_stage(geom, season)
    means = _region_means(geom, start, end, use_actual_et)
    wb = water_deficit(crop, stage, means["et0"], means["rain"], means["aet"])
    advisory = advisory_for_deficit(wb["deficit_mm"])
    return {"stage": stage, "water_balance": wb, "advisory": advisory}


@router.post("/advisory")
def advisory(req: AnalysisRequest, crop: str = Query(default="others"),
             use_actual_et: bool = Query(default=False)) -> dict:
    """AOI-level 8-day water deficit and irrigation advisory.

    `use_actual_et=false` (default) uses the deficit-first balance
    (ETc - effective rainfall); set true to fold in MODIS actual ET.
    """
    _, bbox, label = resolve_geometry(req.region_id, req.bbox)
    result = _advisory(label, tuple(bbox), req.season, crop, use_actual_et)
    return {
        "region": label, "season": req.season, "crop": crop,
        "stage": result["stage"], "stage_label": STAGE_LABELS.get(result["stage"]),
        "water_balance": result["water_balance"], "advisory": result["advisory"],
        "legend": advisory_legend(),
    }


@router.get("/water-balance")
def water_balance_series(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
    crop: str = Query(default="others"),
) -> dict:
    """Time-series of ETc, effective rainfall and deficit across the season."""
    geom, _, _ = resolve_geometry(region_id, None)
    series = []
    for w_start, w_end in SEASONS[season]["windows"]:
        stage = _detect_stage(geom, season)
        means = _region_means(geom, w_start, w_end, False)
        wb = water_deficit(crop, stage, means["et0"], means["rain"])
        series.append({"date": w_start, "etc_mm": wb["etc_mm"],
                       "effective_rainfall_mm": wb["effective_rainfall_mm"],
                       "deficit_mm": wb["deficit_mm"], "stage": stage})
    return {"region": region_id, "season": season, "crop": crop, "series": series}


@router.get("/tiles")
def advisory_tiles(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
    crop: str = Query(default="others"),
) -> dict:
    """XYZ tile-URL template for a per-pixel advisory raster.

    Builds a pixel-wise deficit image: ETc(pixel) - effective rainfall(pixel),
    then bins it into advisory codes for rendering.
    """
    geom, _, _ = resolve_geometry(region_id, None)
    start, end = SEASONS[season]["windows"][-1]
    stage = _detect_stage(geom, season)
    from services.water_balance import kc_for
    from utils.constants import EFFECTIVE_RAINFALL_FRACTION

    et0 = reference_et0(geom, start, end)
    rain = rainfall_total(geom, start, end).resample("bilinear").reproject(
        crs=et0.projection())
    etc = et0.multiply(kc_for(crop, stage)).rename("etc")
    deficit = etc.subtract(rain.multiply(EFFECTIVE_RAINFALL_FRACTION)).max(0).rename("deficit")
    # Bin to codes 0=adequate..3=critical using the finite bin edges.
    edges = [b["max_deficit"] for b in ADVISORY_BINS[:-1]]  # [5, 15, 30]
    codes = ee.Image(0)
    for i, edge in enumerate(edges):
        codes = codes.where(deficit.gt(edge), i + 1)
    codes = codes.updateMask(deficit.mask()).clip(geom)
    vis = {"min": 0, "max": 3, "palette": ADVISORY_PALETTE}
    return {"tile_url": map_tile_url(codes, vis), "legend": advisory_legend(), "stage": stage}
