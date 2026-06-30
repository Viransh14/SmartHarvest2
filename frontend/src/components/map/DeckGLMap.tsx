import { useEffect, useMemo, useRef } from "react";
import Map, { type MapRef } from "react-map-gl/maplibre";
import { MapboxOverlay } from "@deck.gl/mapbox";
import { GeoJsonLayer } from "@deck.gl/layers";
import type { GeoJSON } from "@/types/domain";
import { DEFAULT_VIEW, OSM_STYLE } from "@/utils/constants";
import { confidenceAlpha, hexToRgba } from "@/utils/colors";

interface Props {
  geojson?: GeoJSON | null;
  // "crop" uses confidence for opacity; others use a flat alpha.
  shadeByConfidence?: boolean;
  onMapClick?: (lat: number, lon: number) => void;
  marker?: { lat: number; lon: number } | null;
  center?: { lat: number; lon: number };
}

// Central map: MapLibre + OSM basemap with a Deck.gl GeoJsonLayer overlay.
export function DeckGLMap({
  geojson,
  shadeByConfidence,
  onMapClick,
  marker,
  center,
}: Props) {
  const mapRef = useRef<MapRef | null>(null);
  const overlayRef = useRef<MapboxOverlay | null>(null);

  const layers = useMemo(() => {
    const ls: any[] = [];
    if (geojson) {
      ls.push(
        new GeoJsonLayer({
          id: "analysis-layer",
          data: geojson as any,
          pickable: true,
          stroked: true,
          filled: true,
          getFillColor: (f: any) => {
            const color = f.properties?.color || "#7cb342";
            const alpha = shadeByConfidence
              ? confidenceAlpha(f.properties?.confidence)
              : 170;
            return hexToRgba(color, alpha);
          },
          getLineColor: [15, 23, 42, 200],
          getLineWidth: 1,
          lineWidthUnits: "pixels",
        }),
      );
    }
    if (marker) {
      ls.push(
        new GeoJsonLayer({
          id: "click-marker",
          data: {
            type: "FeatureCollection",
            features: [
              {
                type: "Feature",
                geometry: { type: "Point", coordinates: [marker.lon, marker.lat] },
                properties: {},
              },
            ],
          } as any,
          pointType: "circle",
          getPointRadius: 6,
          pointRadiusUnits: "pixels",
          getFillColor: [255, 255, 255, 255],
          getLineColor: [51, 105, 30, 255],
          stroked: true,
          getLineWidth: 2,
          lineWidthUnits: "pixels",
        }),
      );
    }
    return ls;
  }, [geojson, marker, shadeByConfidence]);

  // Push layers into the Deck.gl overlay whenever they change.
  useEffect(() => {
    overlayRef.current?.setProps({ layers });
  }, [layers]);

  const initialView = useMemo(
    () => ({
      ...DEFAULT_VIEW,
      longitude: center?.lon ?? DEFAULT_VIEW.longitude,
      latitude: center?.lat ?? DEFAULT_VIEW.latitude,
    }),
    [center],
  );

  return (
    <Map
      ref={mapRef}
      initialViewState={initialView}
      mapStyle={OSM_STYLE as any}
      onLoad={(e) => {
        const overlay = new MapboxOverlay({ interleaved: false, layers });
        overlayRef.current = overlay;
        e.target.addControl(overlay as any);
      }}
      onClick={(e) => onMapClick?.(e.lngLat.lat, e.lngLat.lng)}
      style={{ position: "absolute", inset: 0 }}
    />
  );
}
