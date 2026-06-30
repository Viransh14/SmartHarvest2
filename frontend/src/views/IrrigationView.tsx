import { useEffect, useState } from "react";
import { TopBar } from "@/components/layout/TopBar";
import { MapWorkspace } from "./MapWorkspace";
import { fetchAdvisory } from "@/api/endpoints";
import { useApp } from "@/state/AppContext";
import type { AdvisoryResponse } from "@/types/domain";
import { fmtMm } from "@/utils/formatters";

export function IrrigationView() {
  const { regionId, season, crop } = useApp();
  const [advisory, setAdvisory] = useState<AdvisoryResponse | null>(null);

  useEffect(() => {
    let active = true;
    setAdvisory(null);
    fetchAdvisory(regionId, season, crop)
      .then((a) => active && setAdvisory(a))
      .catch(() => active && setAdvisory(null));
    return () => {
      active = false;
    };
  }, [regionId, season, crop]);

  return (
    <div className="flex h-full flex-col">
      <TopBar
        title="Irrigation Advisory"
        subtitle="8-day crop water deficit (ETc − effective rainfall) · click a field for the recommendation"
      />
      <div className="relative flex-1">
        <MapWorkspace kind="irrigation" legendTitle="Stress level" />

        {advisory && (
          <div className="absolute bottom-8 right-3 z-10 w-72 rounded-xl border border-slate-700 bg-slate-900/95 p-4 backdrop-blur">
            <div className="text-xs uppercase tracking-wide text-slate-400">
              AOI advisory · {advisory.crop} · {advisory.stage_label}
            </div>
            <div
              className="mt-1 text-3xl font-bold"
              style={{ color: advisory.advisory.color }}
            >
              {fmtMm(advisory.advisory.recommended_irrigation_mm)}
            </div>
            <div className="text-sm" style={{ color: advisory.advisory.color }}>
              {advisory.advisory.label}
            </div>
            <div className="mt-3 grid grid-cols-2 gap-2 text-xs text-slate-300">
              <div>ETc<br /><span className="text-slate-100">{fmtMm(advisory.water_balance.etc_mm)}</span></div>
              <div>Eff. rain<br /><span className="text-slate-100">{fmtMm(advisory.water_balance.effective_rainfall_mm)}</span></div>
              <div>Kc<br /><span className="text-slate-100">{advisory.water_balance.kc}</span></div>
              <div>Deficit<br /><span className="text-slate-100">{fmtMm(advisory.water_balance.deficit_mm)}</span></div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
