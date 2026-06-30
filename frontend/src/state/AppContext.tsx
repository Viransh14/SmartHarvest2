import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { getHealth, type HealthResponse } from "@/api/client";
import { fetchPresets } from "@/api/endpoints";
import type { RegionPreset, SeasonInfo } from "@/types/domain";

interface AppState {
  regions: RegionPreset[];
  seasons: SeasonInfo[];
  regionId: string;
  season: string;
  crop: string;
  stage: string; // "auto" or an explicit stage key
  health: HealthResponse | null;
  loadingMeta: boolean;
  setRegionId: (id: string) => void;
  setSeason: (s: string) => void;
  setCrop: (c: string) => void;
  setStage: (s: string) => void;
  refreshHealth: () => void;
  region?: RegionPreset;
}

const Ctx = createContext<AppState | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [regions, setRegions] = useState<RegionPreset[]>([]);
  const [seasons, setSeasons] = useState<SeasonInfo[]>([]);
  const [regionId, setRegionId] = useState("bhakra");
  const [season, setSeason] = useState("kharif_2024");
  const [crop, setCrop] = useState("wheat");
  const [stage, setStage] = useState("auto");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loadingMeta, setLoadingMeta] = useState(true);

  const refreshHealth = () => {
    getHealth().then(setHealth).catch(() => setHealth(null));
  };

  useEffect(() => {
    let active = true;
    Promise.all([fetchPresets(), getHealth().catch(() => null)])
      .then(([presets, h]) => {
        if (!active) return;
        setRegions(presets.regions);
        setSeasons(presets.seasons);
        if (presets.seasons[0]) setSeason((s) => s || presets.seasons[0].id);
        if (h) setHealth(h);
      })
      .finally(() => active && setLoadingMeta(false));
    return () => {
      active = false;
    };
  }, []);

  const region = useMemo(
    () => regions.find((r) => r.id === regionId),
    [regions, regionId],
  );

  const value: AppState = {
    regions,
    seasons,
    regionId,
    season,
    crop,
    stage,
    health,
    loadingMeta,
    setRegionId,
    setSeason,
    setCrop,
    setStage,
    refreshHealth,
    region,
  };

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useApp(): AppState {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useApp must be used within AppProvider");
  return ctx;
}
