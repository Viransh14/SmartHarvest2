import { useEffect, useState } from "react";
import { TopBar } from "@/components/layout/TopBar";
import {
  NDVITimeSeries,
  StressTimeline,
  WaterBalanceChart,
} from "@/components/charts/Charts";
import { StatCard } from "@/components/shared/StatCard";
import { ErrorBanner } from "@/components/shared/Feedback";
import {
  fetchNdviSeries,
  fetchStages,
  fetchStressSeries,
  fetchWaterBalance,
} from "@/api/endpoints";
import { useApp } from "@/state/AppContext";
import type {
  PhenologyResponse,
  TimePoint,
  WaterBalancePoint,
} from "@/types/domain";
import { fmtDate } from "@/utils/formatters";

export function TimeSeriesView() {
  const { regionId, season, crop } = useApp();
  const [ndvi, setNdvi] = useState<TimePoint[]>([]);
  const [stress, setStress] = useState<TimePoint[]>([]);
  const [wb, setWb] = useState<WaterBalancePoint[]>([]);
  const [pheno, setPheno] = useState<PhenologyResponse | null>(null);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    let active = true;
    setError(null);
    Promise.all([
      fetchNdviSeries(regionId, season),
      fetchStages(regionId, season),
      fetchWaterBalance(regionId, season, crop),
      fetchStressSeries(regionId, season),
    ])
      .then(([n, p, w, s]) => {
        if (!active) return;
        setNdvi(n.series);
        setPheno(p);
        setStress(s.series);
        setWb(w.series);
      })
      .catch((e) => active && setError(e));
    return () => {
      active = false;
    };
  }, [regionId, season, crop]);

  const ph = pheno?.phenology;

  return (
    <div className="flex h-full flex-col">
      <TopBar
        title="Time-series Analysis"
        subtitle="Phenology, vegetation vigour and the seasonal water balance"
      />
      <div className="flex-1 overflow-auto p-6 space-y-4">
        {error ? <ErrorBanner error={error} /> : null}

        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          <StatCard label="Start of season" value={fmtDate(ph?.sos)} />
          <StatCard label="Peak growth" value={fmtDate(ph?.peak)} />
          <StatCard label="Senescence" value={fmtDate(ph?.senescence)} />
          <StatCard label="Maturity" value={fmtDate(ph?.maturity)} />
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <NDVITimeSeries data={ndvi} />
          <StressTimeline data={stress} />
        </div>
        <WaterBalanceChart data={wb} />
      </div>
    </div>
  );
}
