// Client-side view constants (kept in sync with backend utils/constants.py).

export const CROP_OPTIONS = [
  { key: "rice", label: "Rice" },
  { key: "wheat", label: "Wheat" },
  { key: "cotton", label: "Cotton" },
  { key: "others", label: "Others" },
];

export const STAGE_OPTIONS = [
  { key: "auto", label: "Auto (detected)" },
  { key: "initial", label: "Sowing / Initial" },
  { key: "development", label: "Vegetative / Development" },
  { key: "mid", label: "Flowering / Mid-season" },
  { key: "late", label: "Maturity / Late-season" },
];

// Default map view (Karnal 20×20 km pilot area centroid).
export const DEFAULT_VIEW = {
  longitude: 77.0,
  latitude: 29.7,
  zoom: 12,
  pitch: 0,
  bearing: 0,
};

// Free OSM raster basemap style for MapLibre (no token required).
export const OSM_STYLE = {
  version: 8 as const,
  sources: {
    osm: {
      type: "raster" as const,
      tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
      tileSize: 256,
      attribution: "© OpenStreetMap contributors",
    },
  },
  layers: [{ id: "osm", type: "raster" as const, source: "osm" }],
};
