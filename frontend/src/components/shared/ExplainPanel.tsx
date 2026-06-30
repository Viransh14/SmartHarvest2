import { Droplets, X } from "lucide-react";
import type { ExplainResponse } from "@/types/domain";
import { fmtMm } from "@/utils/formatters";

// The "Why?" cascade — renders the reasoning chain behind a field's verdict.
export function ExplainPanel({
  data,
  loading,
  onClose,
}: {
  data: ExplainResponse | null;
  loading: boolean;
  onClose: () => void;
}) {
  return (
    <div className="absolute right-3 top-3 z-30 w-80 max-h-[80%] overflow-auto rounded-xl border border-slate-700 bg-slate-900/95 shadow-2xl backdrop-blur">
      <div className="flex items-center justify-between border-b border-slate-700 px-4 py-3">
        <div className="flex items-center gap-2 text-sm font-semibold text-leaf-400">
          <Droplets className="h-4 w-4" /> Why this advisory?
        </div>
        <button onClick={onClose} className="text-slate-400 hover:text-slate-200">
          <X className="h-4 w-4" />
        </button>
      </div>

      {loading && <div className="px-4 py-6 text-sm text-slate-400">Analysing field…</div>}

      {!loading && data && (
        <div className="px-4 py-3">
          <div className="mb-3 text-xs text-slate-400">
            {data.location.lat.toFixed(4)}, {data.location.lon.toFixed(4)}
          </div>

          <ol className="relative border-l border-slate-700 pl-4 space-y-3">
            {data.factors.map((f, i) => (
              <li key={i} className="relative">
                <span className="absolute -left-[21px] top-1 h-2.5 w-2.5 rounded-full bg-leaf-500" />
                <div className="text-xs uppercase tracking-wide text-slate-500">
                  {f.factor}
                </div>
                <div className="text-sm font-medium text-slate-100">{f.value}</div>
                <div className="text-xs text-slate-400">{f.interpretation}</div>
              </li>
            ))}
          </ol>

          <div
            className="mt-4 rounded-lg border px-3 py-2"
            style={{ borderColor: data.advisory.color, background: `${data.advisory.color}1a` }}
          >
            <div className="text-xs text-slate-400">Recommended irrigation</div>
            <div className="text-2xl font-bold" style={{ color: data.advisory.color }}>
              {fmtMm(data.recommended_irrigation_mm)}
            </div>
            <div className="text-xs text-slate-300">{data.advisory.label}</div>
          </div>
        </div>
      )}
    </div>
  );
}
