"""Domain constants: crops, growth stages, FAO-56 Kc, stress thresholds, AOIs.

Single source of truth for the backend. Crop classes are deliberately limited
to four well-separated classes (rice, wheat, cotton, others) to push
classification accuracy toward the >85% target.
"""
from __future__ import annotations

# --- Crop classes -----------------------------------------------------------
# Integer codes are what the Random Forest predicts; keep the order stable so
# saved models stay aligned with these labels.
CROP_CLASSES: list[dict] = [
    {"code": 0, "key": "rice", "label": "Rice", "color": "#2563eb"},
    {"code": 1, "key": "wheat", "label": "Wheat", "color": "#eab308"},
    {"code": 2, "key": "cotton", "label": "Cotton", "color": "#ec4899"},
    {"code": 3, "key": "others", "label": "Others", "color": "#9ca3af"},
]
CROP_BY_CODE: dict[int, dict] = {c["code"]: c for c in CROP_CLASSES}
CROP_BY_KEY: dict[str, dict] = {c["key"]: c for c in CROP_CLASSES}

# --- Growth stages (phenology) ----------------------------------------------
GROWTH_STAGES: list[str] = ["initial", "development", "mid", "late"]
# Friendlier names used in explanations / UI.
STAGE_LABELS: dict[str, str] = {
    "initial": "Sowing / Initial",
    "development": "Vegetative / Development",
    "mid": "Flowering / Mid-season",
    "late": "Maturity / Late-season",
}
# Relative water demand per stage, for the explainability cascade.
STAGE_WATER_DEMAND: dict[str, str] = {
    "initial": "low",
    "development": "moderate",
    "mid": "high",
    "late": "low",
}

# --- FAO-56 crop coefficients (Kc) by crop key and growth stage -------------
# Source: FAO Irrigation & Drainage Paper 56 (standard tabulated values).
KC_TABLE: dict[str, dict[str, float]] = {
    "rice":      {"initial": 1.05, "development": 1.20, "mid": 1.20, "late": 0.90},
    "wheat":     {"initial": 0.30, "development": 0.70, "mid": 1.15, "late": 0.40},
    "cotton":    {"initial": 0.35, "development": 0.70, "mid": 1.20, "late": 0.50},
    # "others" uses a generic mixed-cropland coefficient.
    "others":    {"initial": 0.40, "development": 0.75, "mid": 1.00, "late": 0.55},
}

# Effective-rainfall fraction (FAO simple method): ~80% of gross rainfall is
# usable by the crop; the rest is runoff / deep percolation.
EFFECTIVE_RAINFALL_FRACTION: float = 0.8

# --- Stress (VCI) classification --------------------------------------------
# Base VCI thresholds; the active threshold shifts per growth stage (see below).
STRESS_LEVELS: list[dict] = [
    {"key": "none", "label": "No stress", "color": "#16a34a", "vci_min": 60},
    {"key": "mild", "label": "Mild stress", "color": "#a3e635", "vci_min": 40},
    {"key": "moderate", "label": "Moderate stress", "color": "#f59e0b", "vci_min": 20},
    {"key": "severe", "label": "Severe stress", "color": "#dc2626", "vci_min": 0},
]
# Per-stage VCI adjustment: during high-demand stages (mid) we treat the crop as
# more stress-prone (raise effective VCI cutoffs); during late season we relax.
STAGE_VCI_OFFSET: dict[str, float] = {
    "initial": 0.0,
    "development": 0.0,
    "mid": 10.0,    # stricter: VCI 50 during flowering already reads as mild
    "late": -10.0,  # lenient: lower VCI is normal during senescence
}

# --- Irrigation advisory bins (deficit in mm per 8-day period) --------------
ADVISORY_BINS: list[dict] = [
    {"key": "adequate", "label": "Adequate", "color": "#16a34a", "max_deficit": 5},
    {"key": "monitor", "label": "Monitor", "color": "#eab308", "max_deficit": 15},
    {"key": "deficit", "label": "Irrigate soon", "color": "#f97316", "max_deficit": 30},
    {"key": "critical", "label": "Critical - irrigate now", "color": "#dc2626", "max_deficit": float("inf")},
]

# --- Pilot areas (AOIs) ------------------------------------------------------
# Bounding boxes as [west, south, east, north] (lon/lat, EPSG:4326).
PRESET_REGIONS: list[dict] = [
    {
        "id": "bhakra",
        "name": "Karnal — Bhakra Canal (20×20 km)",
        "bbox": [76.9, 29.61, 77.1, 29.79],
        "description": "Rice-wheat heartland; dense canal irrigation, Karnal district.",
        "default": True,
    },
    {
        "id": "kaithal",
        "name": "Kaithal — Bhakra Canal (20×20 km)",
        "bbox": [76.3, 29.90, 76.5, 30.08],
        "description": "Rice-cotton transition zone, Kaithal district.",
        "default": False,
    },
    {
        "id": "kurukshetra",
        "name": "Kurukshetra — Bhakra Canal (20×20 km)",
        "bbox": [76.7, 29.87, 76.9, 30.05],
        "description": "Wheat-dominant command area, Kurukshetra district.",
        "default": False,
    },
]
PRESET_BY_ID: dict[str, dict] = {r["id"]: r for r in PRESET_REGIONS}

# --- Season windows (kharif/rabi) for multi-temporal compositing ------------
# Used to build the feature stack across the growing season.
SEASONS: dict[str, dict] = {
    "kharif_2024": {
        "label": "Kharif 2024 (monsoon)",
        "start": "2024-06-01",
        "end": "2024-11-15",
        # Sub-windows for multi-temporal features (early, mid, late).
        "windows": [
            ("2024-06-15", "2024-07-31"),
            ("2024-08-01", "2024-09-15"),
            ("2024-09-16", "2024-11-01"),
        ],
    },
    "rabi_2024_25": {
        "label": "Rabi 2024-25 (winter)",
        "start": "2024-11-15",
        "end": "2025-04-15",
        "windows": [
            ("2024-11-15", "2024-12-31"),
            ("2025-01-01", "2025-02-15"),
            ("2025-02-16", "2025-04-01"),
        ],
    },
}
DEFAULT_SEASON = "kharif_2024"
