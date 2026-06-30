# AgriPulse — AI-Driven Crop Type, Moisture Stress & Irrigation Advisory

A full-stack prototype for **Bharatiya Antariksh Hackathon (BAH) 2026**:
automated crop-type classification, phenology-aware moisture-stress detection,
and 8-day irrigation advisory for canal command areas, from moderate-resolution
**optical (Sentinel-2)** and **microwave SAR (Sentinel-1)** satellite data via
**Google Earth Engine**.

```
┌────────────┐   REST   ┌──────────────┐   ee API   ┌─────────────────────┐
│  React SPA │ ───────► │   FastAPI    │ ─────────► │  Google Earth Engine │
│ Deck.gl +  │ ◄─────── │  (Python)    │ ◄───────── │  S2 / S1 / MODIS /   │
│ MapLibre   │  JSON +  │  RF + water  │  tiles +   │  CHIRPS collections  │
│            │  tiles   │  balance     │  vectors   │                      │
└────────────┘          └──────────────┘            └─────────────────────┘
```

## Features

- **Crop classification** — Random Forest (scikit-learn for metrics + GEE
  `smileRandomForest` for the map) over a multi-temporal optical+SAR feature
  stack. 4 classes (rice / wheat / cotton / others). Reports Overall Accuracy &
  Kappa, plus per-field **confidence %**.
- **Phenology & moisture stress** — Savitzky-Golay phenology (SOS / peak /
  senescence / maturity) and **stage-aware VCI** stress classification.
- **Irrigation advisory** — FAO-56 `ETc = Kc·ET0`, deficit-first water balance
  (`ETc − effective rainfall`, with optional MODIS actual-ET refinement),
  binned into colour-coded advisory levels with recommended irrigation (mm).
- **Explainability** — click any field for a "Why?" cascade: NDVI vs baseline →
  NDWI → growth stage → water demand → recommended irrigation.
- **Dashboard** — Deck.gl + MapLibre (free OSM basemap, no Mapbox token), crop /
  stress / advisory layers, Recharts time-series, on-disk result caching.

## Prerequisites

- Python 3.11+ (tested on 3.14), Node 18+ (tested on 22)
- A **Google Earth Engine** account (the app shows live GEE data only).

### Earth Engine setup (required to see data)

1. Sign up at <https://earthengine.google.com/signup>.
2. Create a Google Cloud project and enable the **Earth Engine API**.
3. **Either** (deployment): create a service account, grant Earth Engine access,
   download its JSON key, and set in `backend/.env`:
   ```
   GEE_SERVICE_ACCOUNT_KEY=C:/path/to/key.json
   GEE_PROJECT=your-gcp-project-id
   ```
   **Or** (local dev): run `earthengine authenticate` once and set `GEE_PROJECT`.

`GET /api/health` reports `gee: ok` once auth succeeds — until then, analysis
endpoints return a clear `503` (the UI badge shows "GEE not connected").

## Run

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows;  source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
cp .env.example .env             # then fill in GEE creds
uvicorn main:app --reload        # http://localhost:8000  (docs at /docs)
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env             # defaults are fine for local dev
npm run dev                      # http://localhost:5173  (proxies /api -> :8000)
```

## Ground truth

Crop classification trains on labelled points in
`backend/ml/ground_truth/<region>.geojson` (property `crop` ∈ rice/wheat/cotton/
others). A small **seed** file for the Bhakra pilot is bundled — replace it with
real ground truth for the >85% accuracy target. See that folder's README.

## Pilot area

**Bhakra Canal Command (Haryana/Punjab)** — wheat-rice rotation, India's most
studied command area. Two more presets (Mahi, Tungabhadra) are configured in
`backend/utils/constants.py`; the architecture scales to any AOI/season.

## Project layout

```
backend/   FastAPI · GEE services · RF classifier · water balance · explainability
frontend/  Vite + React + Deck.gl + MapLibre dashboard
notebooks/ (optional) Jupyter scripts for GEE prototyping
```

## Tech

Python · FastAPI · Google Earth Engine · scikit-learn · scipy · diskcache ·
React · TypeScript · Vite · Deck.gl · MapLibre GL · Recharts · Tailwind CSS.
