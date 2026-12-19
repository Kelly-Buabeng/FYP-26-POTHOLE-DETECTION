"use client";
import { useEffect, useRef, useState } from "react";
import { Map as CanvasMap, setWorkerUrl, Marker, type StyleSpecification } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import { MapTools } from "@/features/geospatial/controls";
import type { Place } from "./service";
import { Button } from "@/components/ui/controls";

function style(): StyleSpecification {
  const css = getComputedStyle(document.documentElement);
  const token = (name: string) => css.getPropertyValue("--" + name).trim();
  // Local study geometry only. No street, boundary or tile service.
  const streets = Array.from({ length: 17 }, (_, i) => [
    [
      [-0.23 + i * 0.006, 5.54],
      [-0.212 + i * 0.006, 5.62],
    ],
    [
      [-0.23, 5.54 + i * 0.005],
      [-0.128, 5.55 + i * 0.005],
    ],
  ]).flat();
  return {
    version: 8,
    sources: {
      roads: {
        type: "geojson",
        data: {
          type: "Feature",
          properties: {},
          geometry: { type: "MultiLineString", coordinates: streets },
        },
      },
    },
    layers: [
      { id: "land", type: "background", paint: { "background-color": token("land") } },
      {
        id: "roads",
        type: "line",
        source: "roads",
        paint: {
          "line-color": token("road"),
          "line-width": ["interpolate", ["linear"], ["zoom"], 10, 1, 15, 10],
        },
      },
    ],
  };
}
type Props = {
  study?: (map: CanvasMap) => () => void;
  points?: Place[];
  active?: string;
  choose?: (p: Place) => void;
  pin?: [number, number];
  adjust?: (lng: number, lat: number) => void;
};
export default function CitizenMap({ study, points, active, choose, pin, adjust }: Props) {
  const host = useRef<HTMLDivElement>(null);
  const [map, setMap] = useState<CanvasMap | null>(null);
  const [failed, setFailed] = useState(false);
  const [visible, toggle] = useState(true);
  const [zoom, setZoom] = useState(12);
  const [attempt, retry] = useState(0);
  useEffect(() => {
    if (!host.current) return;
    let m: CanvasMap;
    try {
      setWorkerUrl(new URL("/citizen-map/maplibre-gl-worker.mjs", location.origin).href);
      m = new CanvasMap({
        container: host.current,
        style: style(),
        center: [-0.186, 5.58],
        zoom: 11.5,
        attributionControl: false,
        renderWorldCopies: false,
      });
    } catch {
      queueMicrotask(() => setFailed(true));
      return;
    }
    m.on("load", () => setMap(m));
    m.on("error", () => setFailed(true));
    m.on("zoomend", () => setZoom(Math.floor(m.getZoom())));
    const watch = new MutationObserver(() => m.setStyle(style()));
    watch.observe(document.documentElement, { attributes: true, attributeFilter: ["data-tone"] });
    const size = new ResizeObserver(() => m.resize());
    size.observe(host.current);
    return () => {
      watch.disconnect();
      size.disconnect();
      m.remove();
    };
  }, [attempt]);
  useEffect(() => {
    if (map && study) return study(map);
  }, [map, study]);
  const lng = pin?.[0],
    lat = pin?.[1];
  useEffect(() => {
    if (!map || !adjust) return;
    const handler = (e: { lngLat: { lng: number; lat: number } }) =>
      adjust(e.lngLat.lng, e.lngLat.lat);
    map.on("click", handler);
    let marker: Marker | undefined;
    if (lng !== undefined && lat !== undefined) {
      map.jumpTo({ center: [lng, lat] });
      marker = new Marker({
        draggable: true,
        color: getComputedStyle(document.documentElement).getPropertyValue("--action").trim(),
      })
        .setLngLat([lng, lat])
        .addTo(map);
      marker.on("dragend", () => {
        const p = marker!.getLngLat();
        adjust(p.lng, p.lat);
      });
    }
    return () => {
      map.off("click", handler);
      marker?.remove();
    };
  }, [map, adjust, lng, lat]);
  useEffect(() => {
    if (!map || !points || !visible) return;
    const groups: Place[][] = [];
    for (const point of points) {
      const pos = map.project([point.lng, point.lat]);
      const group = groups.find(([p]) => map.project([p.lng, p.lat]).dist(pos) < 40);
      if (group) group.push(point);
      else groups.push([point]);
    }
    const markers = groups.map((group) => {
      const p = group.find((t) => t.id === active) ?? group[0];
      const button = document.createElement("button");
      button.type = "button";
      button.className = "cw-map-dot";
      if (p.severity) {
        button.dataset.level = p.severity;
        button.style.setProperty("--marker", "var(--" + p.severity.toLowerCase() + ")");
      }
      button.dataset.cluster = String(group.length > 1);
      button.textContent =
        group.length > 1 ? "×" + String(group.length) : String(points.indexOf(p) + 1);
      button.setAttribute(
        "aria-label",
        group.length > 1
          ? "Zoom to ×" + group.length + " issues"
          : "Show " + p.title + " on " + p.road + " · " + (points.indexOf(p) + 1),
      );
      button.setAttribute("aria-pressed", String(p.id === active));
      button.onclick = () => {
        if (group.length > 1 && zoom < 19) map.jumpTo({ center: [p.lng, p.lat], zoom: zoom + 2 });
        else choose?.(p);
      };
      return new Marker({ element: button }).setLngLat([p.lng, p.lat]).addTo(map);
    });
    return () => {
      markers.forEach((m) => m.remove());
    };
  }, [map, points, active, choose, visible, zoom]);
  useEffect(() => {
    const p = points?.find((p) => p.id === active);
    if (p && map) map.jumpTo({ center: [p.lng, p.lat], zoom: Math.max(15, map.getZoom()) });
  }, [active, map, points]);
  return (
    <div>
      <div className="rw-map" role="region" aria-label="Synthetic map">
        <div ref={host} />
        {failed ? (
          <div className="cw-aside relative">
            <p>Map unavailable. Use the text controls below.</p>
            <Button
              onClick={() => {
                setMap(null);
                setFailed(false);
                retry((n) => n + 1);
              }}
            >
              Retry map
            </Button>
          </div>
        ) : (
          <>
            {!map && (
              <p role="status" className="relative">
                Loading map…
              </p>
            )}
            {map && (
              <MapTools
                onZoom={(d) => map.jumpTo({ zoom: map.getZoom() + d })}
                layers={[
                  {
                    label: points ? "Incident markers" : "Study roads",
                    visible,
                    toggle: () => {
                      if (!points)
                        map.setLayoutProperty("roads", "visibility", visible ? "none" : "visible");
                      toggle(!visible);
                    },
                  },
                ]}
              />
            )}
          </>
        )}
        <small className="rw-credit">Neuvora · Synthetic geography · MapLibre</small>
      </div>
      <small>
        {points
          ? "Numbers match the list. Groups zoom in. Locations are approximate."
          : "Choose a point or drag the pin. Use coordinates below for a precise edit."}{" "}
        Fictional street grid, unsuitable for navigation.
      </small>
    </div>
  );
}
