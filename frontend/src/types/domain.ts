// Shared domain types mirroring the backend API responses.

export interface LegendItem {
  key: string;
  label: string;
  color: string;
}

export interface RegionPreset {
  id: string;
  name: string;
  bbox: [number, number, number, number];
  description: string;
  default: boolean;
  center: { lon: number; lat: number };
}

export interface SeasonInfo {
  id: string;
  label: string;
  start: string;
  end: string;
}

export interface CropStat {
  crop: string;
  label: string;
  color: string;
  count: number;
  share: number;
}

export type GeoJSON = {
  type: "FeatureCollection";
  features: Array<{
    type: "Feature";
    geometry: any;
    properties: Record<string, any>;
  }>;
};

export interface ClassifyResponse {
  region: string;
  season: string;
  legend: LegendItem[];
  stats: CropStat[];
  geojson: GeoJSON;
}

export interface StressResponse {
  region: string;
  season: string;
  stage: string;
  stage_label: string;
  legend: LegendItem[];
  geojson: GeoJSON;
}

export interface WaterBalance {
  crop: string;
  stage: string;
  kc: number;
  et0_mm: number;
  etc_mm: number;
  rainfall_mm: number;
  effective_rainfall_mm: number;
  actual_et_mm: number | null;
  used_actual_et: boolean;
  deficit_mm: number;
}

export interface Advisory {
  status: string;
  label: string;
  color: string;
  recommended_irrigation_mm: number;
}

export interface AdvisoryResponse {
  region: string;
  season: string;
  crop: string;
  stage: string;
  stage_label: string;
  water_balance: WaterBalance;
  advisory: Advisory;
  legend: LegendItem[];
}

export interface TimePoint {
  date: string;
  value: number | null;
}

export interface WaterBalancePoint {
  date: string;
  etc_mm: number;
  effective_rainfall_mm: number;
  deficit_mm: number;
  stage: string;
}

export interface ExplainFactor {
  factor: string;
  value: string;
  interpretation: string;
}

export interface ExplainResponse {
  location: { lon: number; lat: number };
  season: string;
  stage: string;
  crop: string | null;
  ndvi_drop_pct: number | null;
  vci: number | null;
  water_balance: WaterBalance;
  advisory: Advisory;
  recommended_irrigation_mm: number;
  factors: ExplainFactor[];
}

export interface PhenologyResponse {
  region: string;
  season: string;
  phenology: {
    sos: string | null;
    peak: string | null;
    senescence: string | null;
    maturity: string | null;
    amplitude: number | null;
    smoothed: number[];
  };
  stages: LegendItem[];
  ndvi_series: TimePoint[];
}

export type LayerKind = "crop" | "stress" | "irrigation";
