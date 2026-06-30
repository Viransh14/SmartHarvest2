import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Droplets, Sprout, Target, ThermometerSun } from "lucide-react";
import { TopBar } from "@/components/layout/TopBar";
import { StatCard } from "@/components/shared/StatCard";
import { CropDistPie } from "@/components/charts/Charts";
import { DeckGLMap } from "@/components/map/DeckGLMap";
import { ErrorBanner } from "@/components/shared/Feedback";
import {
  fetchAdvisory,
  fetchClassification,
  fetchClassifyStats,
} from "@/api/endpoints";
import { useApp } from "@/state/AppContext";
import type { AdvisoryResponse, ClassifyResponse, CropStat } from "@/types/domain";
import { fmtMm, fmtPct } from "@/utils/formatters";

export function DashboardView() {
  const { regionId, season, crop, region } = useApp();
  const [classify, setClassify] = useState<ClassifyResponse | null>(null);
  const [stats, setStats] = useState<{ overall_accuracy: number; kappa: number } | null>(null);
  const [advisory, setAdvisory] = useState<AdvisoryResponse | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    Promise.allSettled([
      fetchClassification(regionId, season),
      fetchClassifyStats(regionId, season),
      fetchAdvisory(regionId, season, crop),
    ])
      .then(([c, s, a]) => {
        if (!active) return;
        if (c.status === "fulfilled") setClassify(c.value);
        if (s.status === "fulfilled") setStats(s.value);
        if (a.status === "fulfilled") setAdvisory(a.value);
        if (c.status === "rejected") setError(c.reason);
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [regionId, season, crop]);

  const dominant: CropStat | undefined = classify?.stats
    ?.slice()
    .sort((a, b) => b.count - a.count)[0];

  return (
    <div className="flex h-full flex-col">
      <TopBar title="Dashboard" subtitle="Crop type · moisture stress · irrigation advisory overview" />
      <div className="flex-1 overflow-auto p-6 space-y-4">
        {error ? <ErrorBanner error={error} /> : null}

        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <StatCard
            label="Classification accuracy"
            value={stats ? fmtPct(stats.overall_accuracy, 1) : loading ? "…" : "—"}
            sub={stats ? `Kappa ${stats.kappa.toFixed(2)}` : "Overall accuracy (RF)"}
            icon={<Target className="h-5 w-5" />}
            accent="#7cb342"
          />
          <StatCard
            label="Dominant crop"
            value={dominant?.label ?? (loading ? "…" : "—")}
            sub={dominant ? fmtPct(dominant.share, 0) + " of fields" : "From classification"}
            icon={<Sprout className="h-5 w-5" />}
            accent={dominant?.color ?? "#7cb342"}
          />
          <StatCard
            label="Growth stage"
            value={advisory?.stage_label ?? (loading ? "…" : "—")}
            sub="Phenology-detected"
            icon={<ThermometerSun className="h-5 w-5" />}
            accent="#f59e0b"
          />
          <StatCard
            label="Irrigation need"
            value={advisory ? fmtMm(advisory.advisory.recommended_irrigation_mm) : loading ? "…" : "—"}
            sub={advisory?.advisory.label ?? "8-day deficit"}
            icon={<Droplets className="h-5 w-5" />}
            accent={advisory?.advisory.color ?? "#38bdf8"}
          />
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <div className="relative h-80 overflow-hidden rounded-xl border border-slate-700 lg:col-span-2">
            <DeckGLMap
              geojson={classify?.geojson}
              shadeByConfidence
              center={region?.center}
            />
            <Link
              to="/crops"
              className="absolute right-3 top-3 z-10 rounded-lg bg-slate-900/90 px-3 py-1.5 text-xs text-leaf-300 border border-slate-700 hover:text-leaf-200"
            >
              Open full map →
            </Link>
          </div>
          <div>
            {classify ? (
              <CropDistPie data={classify.stats} />
            ) : (
              <div className="flex h-full items-center justify-center rounded-xl border border-slate-700 bg-slate-800/60 text-sm text-slate-500">
                {loading ? "Classifying…" : "No classification yet"}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
