import type { ReactNode } from "react";

export function StatCard({
  label,
  value,
  sub,
  icon,
  accent = "#7cb342",
}: {
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  icon?: ReactNode;
  accent?: string;
}) {
  return (
    <div className="rounded-xl bg-slate-800/60 border border-slate-700 p-4 flex items-start gap-3">
      {icon && (
        <div
          className="rounded-lg p-2 shrink-0"
          style={{ background: `${accent}22`, color: accent }}
        >
          {icon}
        </div>
      )}
      <div className="min-w-0">
        <div className="text-xs uppercase tracking-wide text-slate-400">{label}</div>
        <div className="text-2xl font-semibold text-slate-100 leading-tight">{value}</div>
        {sub && <div className="text-xs text-slate-400 mt-0.5">{sub}</div>}
      </div>
    </div>
  );
}
