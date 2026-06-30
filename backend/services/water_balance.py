"""Crop water balance and irrigation advisory.

Deficit-first design (per the plan): the baseline deficit depends only on ETc
(= Kc * ET0) and effective rainfall, which have the fewest failure points.
Actual ET (MODIS MOD16) is an OPTIONAL, injectable refinement -- pass
actual_et_mm when available and the deficit accounts for water the crop already
consumed; omit it and the prototype still produces a credible advisory.
"""
from __future__ import annotations

from typing import Optional

from utils.constants import (
    ADVISORY_BINS,
    EFFECTIVE_RAINFALL_FRACTION,
    KC_TABLE,
)


def kc_for(crop_key: str, stage: str) -> float:
    """FAO-56 crop coefficient for a crop + growth stage (with fallbacks)."""
    crop = KC_TABLE.get(crop_key, KC_TABLE["others"])
    return crop.get(stage, crop.get("mid", 1.0))


def etc_mm(crop_key: str, stage: str, et0_mm: float) -> float:
    """Crop water demand ETc = Kc * ET0 (mm per period)."""
    return kc_for(crop_key, stage) * float(et0_mm)


def effective_rainfall(rainfall_mm: float) -> float:
    return EFFECTIVE_RAINFALL_FRACTION * float(rainfall_mm)


def water_deficit(
    crop_key: str,
    stage: str,
    et0_mm: float,
    rainfall_mm: float,
    actual_et_mm: Optional[float] = None,
) -> dict:
    """Compute the 8-day water balance and deficit.

    deficit = ETc - (effective_rainfall [+ actual_et if provided])

    Returns a dict with the full breakdown so the explainability layer can show
    every term.
    """
    etc = etc_mm(crop_key, stage, et0_mm)
    eff_rain = effective_rainfall(rainfall_mm)

    supply = eff_rain
    used_actual_et = actual_et_mm is not None
    if used_actual_et:
        supply += float(actual_et_mm)

    deficit = max(0.0, etc - supply)

    return {
        "crop": crop_key,
        "stage": stage,
        "kc": round(kc_for(crop_key, stage), 3),
        "et0_mm": round(float(et0_mm), 2),
        "etc_mm": round(etc, 2),
        "rainfall_mm": round(float(rainfall_mm), 2),
        "effective_rainfall_mm": round(eff_rain, 2),
        "actual_et_mm": round(float(actual_et_mm), 2) if used_actual_et else None,
        "used_actual_et": used_actual_et,
        "deficit_mm": round(deficit, 2),
    }


def advisory_for_deficit(deficit_mm: float) -> dict:
    """Bin a deficit (mm/8-day) into an irrigation advisory status."""
    for b in ADVISORY_BINS:
        if deficit_mm <= b["max_deficit"]:
            return {
                "status": b["key"],
                "label": b["label"],
                "color": b["color"],
                # Recommend irrigating roughly the deficit, rounded to whole mm.
                "recommended_irrigation_mm": round(max(0.0, deficit_mm)),
            }
    # Defensive fallback (ADVISORY_BINS ends with inf, so unreachable).
    last = ADVISORY_BINS[-1]
    return {
        "status": last["key"],
        "label": last["label"],
        "color": last["color"],
        "recommended_irrigation_mm": round(max(0.0, deficit_mm)),
    }
