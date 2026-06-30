import { TopBar } from "@/components/layout/TopBar";
import { MapWorkspace } from "./MapWorkspace";

export function CropMapView() {
  return (
    <div className="flex h-full flex-col">
      <TopBar
        title="Crop Classification"
        subtitle="Random Forest over multi-temporal optical + SAR signatures · opacity = confidence"
      />
      <div className="relative flex-1">
        <MapWorkspace kind="crop" legendTitle="Crop type" />
      </div>
    </div>
  );
}
