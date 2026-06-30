// Typed wrappers around the backend REST endpoints.
import { api } from "./client";
import type {
  AdvisoryResponse,
  ClassifyResponse,
  ExplainResponse,
  PhenologyResponse,
  RegionPreset,
  SeasonInfo,
  StressResponse,
  TimePoint,
  WaterBalancePoint,
} from "@/types/domain";

export async function fetchPresets(): Promise<{
  regions: RegionPreset[];
  seasons: SeasonInfo[];
}> {
  const { data } = await api.get("/api/regions/presets");
  return data;
}

export async function fetchClassification(
  region_id: string,
  season: string,
): Promise<ClassifyResponse> {
  const { data } = await api.post("/api/classify", { region_id, season });
  return data;
}

export async function fetchClassifyStats(region_id: string, season: string) {
  const { data } = await api.get("/api/classify/stats", {
    params: { region_id, season },
  });
  return data;
}

export async function fetchClassifyTiles(region_id: string, season: string) {
  const { data } = await api.get("/api/classify/tiles", {
    params: { region_id, season },
  });
  return data as { tile_url: string; legend: any[] };
}

export async function fetchStress(
  region_id: string,
  season: string,
  stage?: string,
): Promise<StressResponse> {
  const { data } = await api.post("/api/stress", { region_id, season, stage });
  return data;
}

export async function fetchStages(
  region_id: string,
  season: string,
): Promise<PhenologyResponse> {
  const { data } = await api.get("/api/stress/stages", {
    params: { region_id, season },
  });
  return data;
}

export async function fetchAdvisory(
  region_id: string,
  season: string,
  crop: string,
  use_actual_et = false,
): Promise<AdvisoryResponse> {
  const { data } = await api.post(
    "/api/irrigation/advisory",
    { region_id, season },
    { params: { crop, use_actual_et } },
  );
  return data;
}

export async function fetchWaterBalance(
  region_id: string,
  season: string,
  crop: string,
): Promise<{ series: WaterBalancePoint[] }> {
  const { data } = await api.get("/api/irrigation/water-balance", {
    params: { region_id, season, crop },
  });
  return data;
}

export async function fetchNdviSeries(
  region_id: string,
  season: string,
): Promise<{ series: TimePoint[] }> {
  const { data } = await api.get("/api/timeseries/ndvi", {
    params: { region_id, season },
  });
  return data;
}

export async function fetchStressSeries(
  region_id: string,
  season: string,
): Promise<{ series: TimePoint[] }> {
  const { data } = await api.get("/api/timeseries/stress", {
    params: { region_id, season },
  });
  return data;
}

export async function fetchPixelSeries(
  lat: number,
  lon: number,
  season: string,
  index = "NDVI",
): Promise<{ series: TimePoint[] }> {
  const { data } = await api.get("/api/timeseries/pixel", {
    params: { lat, lon, season, index },
  });
  return data;
}

export async function fetchExplain(
  lat: number,
  lon: number,
  season: string,
  crop?: string,
  stage = "mid",
): Promise<ExplainResponse> {
  const { data } = await api.get("/api/explain", {
    params: { lat, lon, season, crop, stage },
  });
  return data;
}
