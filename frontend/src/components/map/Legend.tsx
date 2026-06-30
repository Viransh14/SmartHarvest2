import type { LegendItem } from "@/types/domain";

export function Legend({ title, items }: { title: string; items: LegendItem[] }) {
  if (!items?.length) return null;
  return (
    <div className="absolute left-3 bottom-8 z-10 rounded-lg border border-slate-700 bg-slate-900/90 px-3 py-2 backdrop-blur">
      <div className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-400">
        {title}
      </div>
      <div className="space-y-1">
        {items.map((it) => (
          <div key={it.key} className="flex items-center gap-2 text-xs text-slate-200">
            <span
              className="inline-block h-3 w-3 rounded-sm"
              style={{ background: it.color }}
            />
            {it.label}
          </div>
        ))}
      </div>
    </div>
  );
}
