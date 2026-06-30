"""Random Forest crop classification (scikit-learn + GEE smileRandomForest).

Two complementary Random Forests, trained on the same labelled samples:

  * scikit-learn RandomForestClassifier -- gives Overall Accuracy, Kappa and
    feature importances on a held-out split, and class probabilities for the
    confidence layer. This is our reported, interpretable model.
  * ee.Classifier.smileRandomForest -- runs server-side to paint the whole
    feature stack into a classified image (for tiles + vectors). GEE cannot run
    a pickled sklearn model over imagery, so the spatial map uses the GEE RF
    trained on identical points; both are Random Forests so results agree.

No XGBoost -- RF only (simpler, stable, interpretable; standard in ISRO work).
"""
from __future__ import annotations

from pathlib import Path

import ee
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import cohen_kappa_score, confusion_matrix
from sklearn.model_selection import train_test_split

from ml.feature_extraction import build_feature_stack, feature_band_names
from ml.training_data import load_ground_truth
from utils.constants import CROP_BY_CODE, CROP_CLASSES

MODELS_DIR = Path(__file__).parent / "models"
N_TREES = 150


def _sample_features(geometry, season, gt_fc):
    """Sample the feature stack at ground-truth points -> ee table -> arrays."""
    stack = build_feature_stack(geometry, season)
    bands = feature_band_names(season)
    sampled = stack.select(bands).sampleRegions(
        collection=gt_fc, properties=["class"], scale=10, geometries=False, tileScale=4,
    )
    info = sampled.getInfo()  # small: a few thousand points
    X, y = [], []
    for feat in info.get("features", []):
        props = feat["properties"]
        row = [props.get(b) for b in bands]
        if any(v is None for v in row):
            continue
        X.append(row)
        y.append(int(props["class"]))
    return np.asarray(X, dtype=float), np.asarray(y, dtype=int), bands


def train(region_id: str, geometry: "ee.Geometry", season: str) -> dict:
    """Train both RFs, persist the sklearn model, and report accuracy.

    Returns a metrics dict (overall_accuracy, kappa, per-class, importances).
    """
    gt_fc = load_ground_truth(region_id, geometry, season)
    X, y, bands = _sample_features(geometry, season, gt_fc)
    if len(X) < 20:
        raise ValueError(
            f"Only {len(X)} usable training samples after feature extraction; "
            "add more ground-truth points or widen the season window."
        )

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y if len(set(y)) > 1 else None
    )
    clf = RandomForestClassifier(n_estimators=N_TREES, random_state=42, oob_score=True, n_jobs=-1)
    clf.fit(X_tr, y_tr)

    y_pred = clf.predict(X_te)
    oa = float((y_pred == y_te).mean())
    kappa = float(cohen_kappa_score(y_te, y_pred))
    present = sorted(set(y))
    cm = confusion_matrix(y_te, y_pred, labels=present).tolist()

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"model": clf, "bands": bands, "season": season, "region": region_id},
        MODELS_DIR / f"{region_id}_{season}.joblib",
    )

    importances = sorted(
        ({"feature": b, "importance": round(float(i), 4)}
         for b, i in zip(bands, clf.feature_importances_)),
        key=lambda d: d["importance"], reverse=True,
    )

    return {
        "region": region_id,
        "season": season,
        "n_samples": int(len(X)),
        "overall_accuracy": round(oa, 4),
        "kappa": round(kappa, 4),
        "oob_score": round(float(clf.oob_score_), 4),
        "classes_present": [CROP_BY_CODE[c]["key"] for c in present],
        "confusion_matrix": cm,
        "feature_importances": importances[:12],
    }


def _gee_rf(geometry, season, gt_fc, bands):
    """Train a server-side RF and return (classified_image, confidence_image)."""
    stack = build_feature_stack(geometry, season).select(bands)
    training = stack.sampleRegions(
        collection=gt_fc, properties=["class"], scale=10, tileScale=4,
    )
    # Probability mode gives us a per-class probability vector for confidence.
    classifier = ee.Classifier.smileRandomForest(N_TREES).train(
        features=training, classProperty="class", inputProperties=bands,
    )
    classified = stack.classify(classifier).rename("crop")

    prob_clf = classifier.setOutputMode("MULTIPROBABILITY")
    prob = stack.classify(prob_clf)  # array image of class probabilities
    confidence = prob.arrayReduce(ee.Reducer.max(), [0]).arrayFlatten([["confidence"]])
    return classified.clip(geometry), confidence.multiply(100).clip(geometry)


def classify_to_geojson(region_id: str, geometry: "ee.Geometry", season: str,
                        scale: int = 100, max_features: int = 2000) -> dict:
    """Classify the AOI and return GeoJSON polygons with crop + confidence."""
    gt_fc = load_ground_truth(region_id, geometry, season)
    bands = feature_band_names(season)
    classified, confidence = _gee_rf(geometry, season, gt_fc, bands)

    # Vectorize the classified image into crop polygons.
    vectors = classified.select("crop").reduceToVectors(
        geometry=geometry, scale=scale, geometryType="polygon",
        eightConnected=False, labelProperty="crop_code",
        maxPixels=1e9, bestEffort=True,
    )
    # Mean confidence per polygon.
    vectors = confidence.reduceRegions(
        collection=vectors, reducer=ee.Reducer.mean(), scale=scale, tileScale=4,
    ).limit(max_features)

    gj = vectors.getInfo()
    for feat in gj.get("features", []):
        props = feat["properties"]
        code = int(props.get("crop_code", 3))
        meta = CROP_BY_CODE.get(code, CROP_BY_CODE[3])
        props["crop"] = meta["key"]
        props["crop_label"] = meta["label"]
        props["color"] = meta["color"]
        conf = props.pop("mean", None)
        props["confidence"] = round(float(conf), 1) if conf is not None else None
    return gj


def classified_image(region_id: str, geometry: "ee.Geometry", season: str) -> "ee.Image":
    """The classified crop image (for tile rendering)."""
    gt_fc = load_ground_truth(region_id, geometry, season)
    bands = feature_band_names(season)
    classified, _ = _gee_rf(geometry, season, gt_fc, bands)
    return classified


def crop_area_stats(geojson: dict) -> list[dict]:
    """Aggregate classified polygons into per-crop counts for the dashboard."""
    counts: dict[str, int] = {}
    for feat in geojson.get("features", []):
        key = feat["properties"].get("crop", "others")
        counts[key] = counts.get(key, 0) + 1
    total = sum(counts.values()) or 1
    out = []
    for c in CROP_CLASSES:
        n = counts.get(c["key"], 0)
        out.append({
            "crop": c["key"], "label": c["label"], "color": c["color"],
            "count": n, "share": round(n / total, 3),
        })
    return out
