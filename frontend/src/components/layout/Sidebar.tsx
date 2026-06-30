import { NavLink } from "react-router-dom";
import { BarChart3, Droplets, LayoutDashboard, Sprout, ThermometerSun } from "lucide-react";
import {
  CropSelector,
  GrowthStageSelector,
  RegionPicker,
  SeasonPicker,
} from "@/components/controls/Selectors";

const nav = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/crops", label: "Crop Classification", icon: Sprout },
  { to: "/stress", label: "Moisture Stress", icon: ThermometerSun },
  { to: "/irrigation", label: "Irrigation Advisory", icon: Droplets },
  { to: "/timeseries", label: "Time-series", icon: BarChart3 },
];

export function Sidebar() {
  return (
    <aside className="flex w-72 shrink-0 flex-col border-r border-slate-800 bg-slate-900">
      <div className="flex items-center gap-2 px-5 py-4 border-b border-slate-800">
        <div className="rounded-lg bg-leaf-700 p-1.5">
          <Sprout className="h-5 w-5 text-leaf-100" />
        </div>
        <div>
          <div className="text-lg font-bold leading-tight text-slate-100">AgriPulse</div>
          <div className="text-[10px] uppercase tracking-wider text-slate-500">
            BAH 2026 · Crop Water Intelligence
          </div>
        </div>
      </div>

      <nav className="px-3 py-3 space-y-1">
        {nav.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
                isActive
                  ? "bg-leaf-700/30 text-leaf-300"
                  : "text-slate-400 hover:bg-slate-800 hover:text-slate-200"
              }`
            }
          >
            <Icon className="h-4 w-4" />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="mt-2 space-y-3 border-t border-slate-800 px-4 py-4">
        <RegionPicker />
        <SeasonPicker />
        <CropSelector />
        <GrowthStageSelector />
      </div>

      <div className="mt-auto px-4 py-3 text-[10px] text-slate-600">
        Optical (Sentinel-2) + SAR (Sentinel-1) · Google Earth Engine
      </div>
    </aside>
  );
}
