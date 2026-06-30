import { useApp } from "@/state/AppContext";
import { CROP_OPTIONS, STAGE_OPTIONS } from "@/utils/constants";

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs uppercase tracking-wide text-slate-400">{label}</span>
      {children}
    </label>
  );
}

const selectCls =
  "w-full rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-sm text-slate-100 focus:border-leaf-500 focus:outline-none";

export function RegionPicker() {
  const { regions, regionId, setRegionId } = useApp();
  return (
    <Field label="Command area">
      <select className={selectCls} value={regionId} onChange={(e) => setRegionId(e.target.value)}>
        {regions.map((r) => (
          <option key={r.id} value={r.id}>
            {r.name}
          </option>
        ))}
      </select>
    </Field>
  );
}

export function SeasonPicker() {
  const { seasons, season, setSeason } = useApp();
  return (
    <Field label="Season">
      <select className={selectCls} value={season} onChange={(e) => setSeason(e.target.value)}>
        {seasons.map((s) => (
          <option key={s.id} value={s.id}>
            {s.label}
          </option>
        ))}
      </select>
    </Field>
  );
}

export function CropSelector() {
  const { crop, setCrop } = useApp();
  return (
    <Field label="Crop (for advisory)">
      <select className={selectCls} value={crop} onChange={(e) => setCrop(e.target.value)}>
        {CROP_OPTIONS.map((c) => (
          <option key={c.key} value={c.key}>
            {c.label}
          </option>
        ))}
      </select>
    </Field>
  );
}

export function GrowthStageSelector() {
  const { stage, setStage } = useApp();
  return (
    <Field label="Growth stage">
      <select className={selectCls} value={stage} onChange={(e) => setStage(e.target.value)}>
        {STAGE_OPTIONS.map((s) => (
          <option key={s.key} value={s.key}>
            {s.label}
          </option>
        ))}
      </select>
    </Field>
  );
}
