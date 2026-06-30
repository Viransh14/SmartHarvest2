import { useCallback, useEffect, useState } from "react";
import { DeckGLMap } from "@/components/map/DeckGLMap";
import { Legend } from "@/components/map/Legend";
import { ExplainPanel } from "@/components/shared/ExplainPanel";
import { ErrorBanner, LoadingOverlay } from "@/components/shared/Feedback";
import { fetchClassification, fetchExplain, fetchStress } from "@/api/endpoints";
import { useApp } from "@/state/AppContext";
import type { ExplainResponse, GeoJSON, LayerKind, LegendItem } from "@/types/domain";

interface LayerData {
  geojson: GeoJSON;
  legend: LegendItem[];
  note?: string;
}

async function loadLayer(
  kind: LayerKind,
  regionId: string,
  season: string,
  stage: string,
): Promise<LayerData> {
  if (kind === "crop") {
    const r = await fetchClassification(regionId, season);
    return { geojson: r.geojson, legend: r.legend };
  }
  // stress + irrigation both render the stress vector surface; irrigation adds
  // the click-through advisory via the explain panel.
  const r = await fetchStress(regionId, season, stage === "auto" ? undefined : stage);
  return { geojson: r.geojson, legend: r.legend, note: `Detected stage: ${r.stage_label}` };
}

export function MapWorkspace({
  kind,
  legendTitle,
}: {
  kind: LayerKind;
  legendTitle: string;
}) {
  const { regionId, season, crop, stage, region } = useApp();
  const [data, setData] = useState<LayerData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const [marker, setMarker] = useState<{ lat: number; lon: number } | null>(null);
  const [explain, setExplain] = useState<ExplainResponse | null>(null);
  const [explainLoading, setExplainLoading] = useState(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    loadLayer(kind, regionId, season, stage)
      .then((d) => active && setData(d))
      .catch((e) => active && setError(e))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [kind, regionId, season, stage]);

  const onMapClick = useCallback(
    (lat: number, lon: number) => {
      setMarker({ lat, lon });
      setExplain(null);
      setExplainLoading(true);
      fetchExplain(lat, lon, season, crop, stage === "auto" ? "mid" : stage)
        .then(setExplain)
        .catch(() => setExplain(null))
        .finally(() => setExplainLoading(false));
    },
    [season, crop, stage],
  );

  return (
    <div className="relative h-full w-full">
      <DeckGLMap
        geojson={data?.geojson}
        shadeByConfidence={kind === "crop"}
        onMapClick={onMapClick}
        marker={marker}
        center={region?.center}
      />
      {loading && <LoadingOverlay />}
      {data && <Legend title={legendTitle} items={data.legend} />}
      {data?.note && (
        <div className="absolute left-3 top-3 z-10 rounded-lg border border-slate-700 bg-slate-900/90 px-3 py-1.5 text-xs text-slate-300 backdrop-blur">
          {data.note} · click any field for the “Why?” breakdown
        </div>
      )}
      {error ? (
        <div className="absolute left-3 top-3 z-10 max-w-md">
          <ErrorBanner error={error} />
        </div>
      ) : null}
      {(explain || explainLoading) && (
        <ExplainPanel
          data={explain}
          loading={explainLoading}
          onClose={() => {
            setExplain(null);
            setMarker(null);
          }}
        />
      )}
    </div>
  );
}
