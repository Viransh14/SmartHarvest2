"""Color ramps for GEE tile rendering and legend payloads."""
from __future__ import annotations

from utils.constants import ADVISORY_BINS, CROP_CLASSES, STRESS_LEVELS

# Palettes are ordered to match the integer class codes GEE will paint.
CROP_PALETTE: list[str] = [c["color"] for c in sorted(CROP_CLASSES, key=lambda c: c["code"])]

# Stress: severe -> none (index 0..3 painted by stress code).
STRESS_PALETTE: list[str] = [s["color"] for s in STRESS_LEVELS]

# Advisory: adequate -> critical.
ADVISORY_PALETTE: list[str] = [b["color"] for b in ADVISORY_BINS]

# Continuous NDVI ramp (brown -> green) for the raw index overlay.
NDVI_PALETTE: list[str] = [
    "#a50026", "#d73027", "#f46d43", "#fdae61", "#fee08b",
    "#d9ef8b", "#a6d96a", "#66bd63", "#1a9850", "#006837",
]
NDVI_VIS = {"min": -0.2, "max": 0.9, "palette": NDVI_PALETTE}


def crop_legend() -> list[dict]:
    return [{"label": c["label"], "color": c["color"], "key": c["key"]} for c in CROP_CLASSES]


def stress_legend() -> list[dict]:
    return [{"label": s["label"], "color": s["color"], "key": s["key"]} for s in STRESS_LEVELS]


def advisory_legend() -> list[dict]:
    return [{"label": b["label"], "color": b["color"], "key": b["key"]} for b in ADVISORY_BINS]
