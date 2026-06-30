import { useApp } from "@/state/AppContext";

export function TopBar({ title, subtitle }: { title: string; subtitle?: string }) {
  const { health, region } = useApp();
  const geeOk = health?.gee === "ok";

  return (
    <header className="flex items-center justify-between border-b border-slate-800 bg-slate-900/80 px-6 py-3 backdrop-blur">
      <div>
        <h1 className="text-lg font-semibold text-slate-100">{title}</h1>
        {subtitle && <p className="text-xs text-slate-400">{subtitle}</p>}
      </div>
      <div className="flex items-center gap-4">
        {region && (
          <span className="text-xs text-slate-400">
            {region.name}
          </span>
        )}
        <span
          className="flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs"
          style={{
            borderColor: geeOk ? "#55883060" : "#b9770060",
            color: geeOk ? "#9ccc65" : "#fbbf24",
            background: geeOk ? "#55883015" : "#b9770015",
          }}
          title={health?.gee_detail?.error || "Earth Engine connected"}
        >
          <span
            className="h-2 w-2 rounded-full"
            style={{ background: geeOk ? "#7cb342" : "#f59e0b" }}
          />
          GEE {geeOk ? "connected" : "not connected"}
        </span>
      </div>
    </header>
  );
}
