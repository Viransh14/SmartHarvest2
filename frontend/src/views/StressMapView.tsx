import { TopBar } from "@/components/layout/TopBar";
import { MapWorkspace } from "./MapWorkspace";

export function StressMapView() {
  return (
    <div className="flex h-full flex-col">
      <TopBar
        title="Moisture Stress"
        subtitle="Stage-aware Vegetation Condition Index (VCI) from NDVI vs multi-year baseline"
      />
      <div className="relative flex-1">
        <MapWorkspace kind="stress" legendTitle="Stress level" />
      </div>
    </div>
  );
}
