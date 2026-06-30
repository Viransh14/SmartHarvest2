"""Phenology metrics from an NDVI time-series.

Given a sequence of (date, NDVI) samples we smooth with a Savitzky-Golay
filter and derive Start-of-Season (SOS), Peak, Senescence and Maturity via
amplitude thresholds (TIMESAT-style). Pure Python/numpy so it can run on a
per-pixel or per-region mean series without GEE round-trips.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Optional

import numpy as np
from scipy.signal import savgol_filter

from utils.constants import GROWTH_STAGES


def _to_date(d) -> date:
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, date):
        return d
    return datetime.fromisoformat(str(d)[:10]).date()


def smooth_ndvi(values: list[float]) -> list[float]:
    """Savitzky-Golay smoothing; window adapts to series length."""
    arr = np.asarray(values, dtype=float)
    n = arr.size
    if n < 5:
        return arr.tolist()
    window = min(7, n if n % 2 == 1 else n - 1)
    if window < 5:
        window = 5
    if window % 2 == 0:
        window -= 1
    window = min(window, n if n % 2 == 1 else n - 1)
    poly = min(3, window - 1)
    try:
        return savgol_filter(arr, window, poly).tolist()
    except Exception:
        return arr.tolist()


def detect_phenology(dates: list, ndvi: list[float]) -> dict:
    """Return SOS/peak/senescence/maturity dates and seasonal amplitude.

    Threshold rules (fraction of amplitude above the seasonal minimum):
      SOS        : rising through 20%
      Peak       : maximum NDVI
      Senescence : falling below 80% of peak
      Maturity   : falling below 50% of peak
    """
    if not ndvi or len(ndvi) < 3:
        return {"sos": None, "peak": None, "senescence": None,
                "maturity": None, "amplitude": None, "smoothed": ndvi}

    ds = [_to_date(d) for d in dates]
    sm = smooth_ndvi(ndvi)
    arr = np.asarray(sm)

    vmin, vmax = float(arr.min()), float(arr.max())
    amplitude = vmax - vmin
    peak_idx = int(arr.argmax())

    sos_thresh = vmin + 0.20 * amplitude
    sen_thresh = vmin + 0.80 * amplitude
    mat_thresh = vmin + 0.50 * amplitude

    # SOS: first rising crossing of the 20% threshold before the peak.
    sos = None
    for i in range(1, peak_idx + 1):
        if arr[i - 1] < sos_thresh <= arr[i]:
            sos = ds[i]
            break

    # Senescence / maturity: first falling crossings after the peak.
    senescence = maturity = None
    for i in range(peak_idx + 1, len(arr)):
        if senescence is None and arr[i] < sen_thresh:
            senescence = ds[i]
        if maturity is None and arr[i] < mat_thresh:
            maturity = ds[i]
            break

    return {
        "sos": sos.isoformat() if sos else None,
        "peak": ds[peak_idx].isoformat(),
        "senescence": senescence.isoformat() if senescence else None,
        "maturity": maturity.isoformat() if maturity else None,
        "amplitude": round(amplitude, 4),
        "smoothed": [round(v, 4) for v in sm],
    }


def stage_for_date(pheno: dict, target) -> str:
    """Map a date to a growth stage using detected phenology boundaries.

    Falls back to 'mid' when phenology is indeterminate so downstream Kc/stress
    logic always has a stage to work with.
    """
    t = _to_date(target)

    def parse(key: str) -> Optional[date]:
        v = pheno.get(key)
        return _to_date(v) if v else None

    sos, peak, sen, mat = parse("sos"), parse("peak"), parse("senescence"), parse("maturity")

    if sos and t < sos:
        return "initial"
    if sos and peak and sos <= t < peak:
        return "development"
    if peak and sen and peak <= t < sen:
        return "mid"
    if sen and t >= sen:
        return "late"
    # Indeterminate -> default to mid-season (highest water demand).
    return "mid" if "mid" in GROWTH_STAGES else GROWTH_STAGES[0]
