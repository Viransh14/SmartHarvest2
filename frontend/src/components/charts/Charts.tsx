import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend as RLegend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { CropStat, TimePoint, WaterBalancePoint } from "@/types/domain";
import { fmtDate } from "@/utils/formatters";

const axis = { stroke: "#64748b", fontSize: 11 };
const grid = "#1e293b";

function ChartCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-800/60 p-4">
      <div className="mb-2 text-sm font-medium text-slate-200">{title}</div>
      <div style={{ width: "100%", height: 220 }}>{children}</div>
    </div>
  );
}

export function NDVITimeSeries({ data }: { data: TimePoint[] }) {
  return (
    <ChartCard title="NDVI — seasonal vegetation vigour">
      <ResponsiveContainer>
        <AreaChart data={data} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
          <defs>
            <linearGradient id="ndvi" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#7cb342" stopOpacity={0.7} />
              <stop offset="100%" stopColor="#7cb342" stopOpacity={0.05} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke={grid} vertical={false} />
          <XAxis dataKey="date" tickFormatter={fmtDate} tick={axis} />
          <YAxis domain={[0, 1]} tick={axis} />
          <Tooltip
            contentStyle={{ background: "#0f172a", border: "1px solid #334155", fontSize: 12 }}
            labelFormatter={fmtDate}
          />
          <Area type="monotone" dataKey="value" stroke="#7cb342" fill="url(#ndvi)" connectNulls />
        </AreaChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}

export function StressTimeline({ data }: { data: TimePoint[] }) {
  return (
    <ChartCard title="NDWI — canopy water (stress proxy)">
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid stroke={grid} vertical={false} />
          <XAxis dataKey="date" tickFormatter={fmtDate} tick={axis} />
          <YAxis domain={[-0.5, 0.6]} tick={axis} />
          <Tooltip
            contentStyle={{ background: "#0f172a", border: "1px solid #334155", fontSize: 12 }}
            labelFormatter={fmtDate}
          />
          <Line type="monotone" dataKey="value" stroke="#38bdf8" dot={false} connectNulls />
        </LineChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}

export function WaterBalanceChart({ data }: { data: WaterBalancePoint[] }) {
  return (
    <ChartCard title="Water balance — ETc vs effective rainfall (mm / window)">
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid stroke={grid} vertical={false} />
          <XAxis dataKey="date" tickFormatter={fmtDate} tick={axis} />
          <YAxis tick={axis} />
          <Tooltip
            contentStyle={{ background: "#0f172a", border: "1px solid #334155", fontSize: 12 }}
            labelFormatter={fmtDate}
          />
          <RLegend wrapperStyle={{ fontSize: 11 }} />
          <Bar dataKey="etc_mm" name="ETc" fill="#f59e0b" />
          <Bar dataKey="effective_rainfall_mm" name="Eff. rainfall" fill="#38bdf8" />
          <Bar dataKey="deficit_mm" name="Deficit" fill="#dc2626" />
        </BarChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}

export function CropDistPie({ data }: { data: CropStat[] }) {
  const filtered = data.filter((d) => d.count > 0);
  return (
    <ChartCard title="Crop distribution (classified polygons)">
      <ResponsiveContainer>
        <PieChart>
          <Pie
            data={filtered}
            dataKey="count"
            nameKey="label"
            innerRadius={45}
            outerRadius={80}
            paddingAngle={2}
          >
            {filtered.map((d) => (
              <Cell key={d.crop} fill={d.color} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{ background: "#0f172a", border: "1px solid #334155", fontSize: 12 }}
          />
          <RLegend wrapperStyle={{ fontSize: 11 }} />
        </PieChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}
