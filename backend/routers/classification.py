"""Crop classification endpoints (Random Forest)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from ml import crop_classifier
from routers.deps import resolve_geometry
from schemas.region import AnalysisRequest
from services.cache import cached
from services.tile_server import map_tile_url
from utils.color_maps import CROP_PALETTE, crop_legend
from utils.constants import CROP_CLASSES

router = APIRouter(prefix="/api/classify", tags=["classification"])


# --- cached compute helpers (serializable args only) ------------------------
@cached("classify_geojson")
def _classify(label: str, bbox: tuple, season: str) -> dict:
    geom, _, region_label = resolve_geometry(None, list(bbox)) if label == "custom" \
        else resolve_geometry(label, None)
    region_id = label if label != "custom" else "bhakra"  # fall back to seeded labels
    gj = crop_classifier.classify_to_geojson(region_id, geom, season)
    return {"geojson": gj, "stats": crop_classifier.crop_area_stats(gj)}


@cached("classify_metrics")
def _train(label: str, bbox: tuple, season: str) -> dict:
    region_id = label if label != "custom" else "bhakra"
    geom, _, _ = resolve_geometry(None, list(bbox)) if label == "custom" \
        else resolve_geometry(label, None)
    return crop_classifier.train(region_id, geom, season)


# --- endpoints --------------------------------------------------------------
@router.post("")
def classify(req: AnalysisRequest) -> dict:
    """Classify the AOI; returns GeoJSON polygons with crop + confidence."""
    _, bbox, label = resolve_geometry(req.region_id, req.bbox)
    result = _classify(label, tuple(bbox), req.season)
    return {
        "region": label, "season": req.season,
        "legend": crop_legend(),
        "stats": result["stats"],
        "geojson": result["geojson"],
    }


@router.get("/stats")
def classify_stats(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
) -> dict:
    """Train/validate the RF and report Overall Accuracy + Kappa + importances."""
    _, bbox, label = resolve_geometry(region_id, None)
    try:
        return _train(label, tuple(bbox), season)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(400, str(exc))


@router.get("/tiles")
def classify_tiles(
    region_id: Optional[str] = Query(default=None),
    season: str = Query(default="kharif_2024"),
) -> dict:
    """Return an XYZ tile-URL template for the classified crop raster."""
    geom, _, label = resolve_geometry(region_id, None)
    region = label if label != "custom" else "bhakra"
    img = crop_classifier.classified_image(region, geom, season)
    vis = {"min": 0, "max": len(CROP_CLASSES) - 1, "palette": CROP_PALETTE}
    return {"tile_url": map_tile_url(img, vis), "legend": crop_legend()}
