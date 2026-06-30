import { Route, Routes } from "react-router-dom";
import { Sidebar } from "@/components/layout/Sidebar";
import { DashboardView } from "@/views/DashboardView";
import { CropMapView } from "@/views/CropMapView";
import { StressMapView } from "@/views/StressMapView";
import { IrrigationView } from "@/views/IrrigationView";
import { TimeSeriesView } from "@/views/TimeSeriesView";

export default function App() {
  return (
    <div className="flex h-screen w-screen overflow-hidden">
      <Sidebar />
      <main className="flex-1 overflow-hidden">
        <Routes>
          <Route path="/" element={<DashboardView />} />
          <Route path="/crops" element={<CropMapView />} />
          <Route path="/stress" element={<StressMapView />} />
          <Route path="/irrigation" element={<IrrigationView />} />
          <Route path="/timeseries" element={<TimeSeriesView />} />
        </Routes>
      </main>
    </div>
  );
}
