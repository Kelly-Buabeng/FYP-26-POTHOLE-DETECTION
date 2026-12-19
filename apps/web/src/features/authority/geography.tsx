"use client";
import { useState } from "react";
import Link from "next/link";
import type { Map as CanvasMap } from "maplibre-gl";
import Map from "@/features/citizen/map";
import "@/features/citizen/citizen.css";
import { type Analysis } from "./analysis";
import { type Item, pathFor } from "./domain";
import { district, level } from "./filters";
import { Select, Input, Button } from "@/components/ui/controls";
import { areaKm, distance, subset, density, position, type Box, type Point } from "./spatial";
import { GeographicGroups, Table } from "./panels";

const initial: Box = [
  [-0.215, 5.55],
  [-0.17, 5.59],
];
const east: Box = [
  [-0.17, 5.55],
  [-0.125, 5.59],
];
function ring([[x, y], [u, v]]: Box) {
  return [
    [x, y],
    [x, v],
    [u, v],
    [u, y],
    [x, y],
  ];
}
// The three selectable synthetic sections trace rows of the existing local grid.
const sections = [2, 7, 12].map((i) => ({
  label: "Study road " + (i + 1) + " · west to east",
  line: [
    [-0.23, 5.54 + i * 0.005],
    [-0.128, 5.55 + i * 0.005],
  ] as Box,
}));
const region: Box = [
  [-0.23, 5.54],
  [-0.13, 5.62],
];
function install(
  map: CanvasMap,
  rows: Item[],
  heat: boolean,
  bounds: boolean,
  box: Box,
  select: (p: Point) => void,
  measuring: boolean,
  section: number,
) {
  const draw = () => {
    if (map.getSource("study")) return;
    map.addSource("study", {
      type: "geojson",
      data: {
        type: "FeatureCollection",
        features: rows.map((r) => ({
          type: "Feature",
          properties: {},
          geometry: { type: "Point", coordinates: position(r) },
        })),
      },
    });
    if (bounds || section >= 0) {
      map.addSource("areas", {
        type: "geojson",
        data: {
          type: "Feature",
          properties: {},
          geometry: {
            type: "MultiLineString",
            coordinates: [
              ...(bounds ? [ring(region)] : []),
              ...(section >= 0 ? [sections[section].line] : []),
            ],
          },
        },
      });
      map.addLayer({
        type: "line",
        id: "sections",
        source: "areas",
        paint: {
          "line-width": 3,
          "line-color": getComputedStyle(document.documentElement)
            .getPropertyValue("--series-a")
            .trim(),
        },
      });
    }
    if (bounds || measuring)
      map.addSource("frames", {
        type: "geojson",
        data: {
          type: "Feature",
          properties: {},
          geometry: {
            type: "MultiLineString",
            coordinates: [
              ...(bounds ? [ring(initial), ring(east)] : []),
              ...(measuring ? [ring(box), box] : []),
            ],
          },
        },
      });
    if (heat)
      map.addLayer({
        type: "heatmap",
        source: "study",
        id: "concentration",
        paint: {
          "heatmap-radius": 44,
          "heatmap-opacity": 0.83,
          "heatmap-color": [
            "interpolate",
            ["linear"],
            ["heatmap-density"],
            0,
            "rgba(48,94,138,0)",
            0.15,
            "#a3c5e5",
            0.55,
            "#477fb3",
            1,
            "#102d51",
          ],
        },
      });
    if (bounds || measuring)
      map.addLayer({
        id: "outline",
        type: "line",
        source: "frames",
        paint: {
          "line-width": 2,
          "line-dasharray": [3, 2],
          "line-color": getComputedStyle(document.documentElement)
            .getPropertyValue("--series-b")
            .trim(),
        },
      });
  };
  function click(e: { lngLat: { lng: number; lat: number } }) {
    const { lng, lat } = e.lngLat;
    if (measuring && insideStudy([lng, lat])) select([+lng.toFixed(5), +lat.toFixed(5)]);
  }
  if (map.isStyleLoaded()) draw();
  map.on("style.load", draw);
  map.on("idle", draw);
  map.on("click", click);
  return () => {
    map.off("style.load", draw);
    map.off("idle", draw);
    map.off("click", click);
    for (const id of ["sections", "outline", "concentration"])
      if (map.getLayer(id)) map.removeLayer(id);
    for (const id of ["areas", "frames", "study"]) if (map.getSource(id)) map.removeSource(id);
  };
}
function insideStudy([lng, lat]: Point) {
  return lng >= -0.4 && lng <= 0 && lat > 5.4 && lat < 5.8;
}
function locations(a: Analysis, layer: string) {
  if (layer === "Recurring candidates") return a.repeats;
  if (layer === "Condition") return a.rows.filter((r) => r.kind === "assets");
  if (layer === "Incidents") return a.created;
  return a.rows.filter(
    (r) =>
      r.kind === layer.toLowerCase() &&
      (layer === "Assets" ||
        a.daily.some((d) => d.day === r.day || d.day === r.due || d.day === r.closed)),
  );
}
export default function Geography({
  data,
  prior,
  drill,
}: {
  data: Analysis;
  prior?: Analysis;
  drill: boolean;
}) {
  const [layer, setLayer] = useState("Incidents"),
    [period, when] = useState("Selected"),
    [mode, choose] = useState("All"),
    [km, radius] = useState(2),
    [heat, toggle] = useState(true),
    [measuring, measure] = useState(false),
    [bounds, overlay] = useState(false),
    [section, inspect] = useState(-1),
    [box, change] = useState<Box>(initial),
    [saved, save] = useState<Box>(east),
    [corner, setCorner] = useState(0),
    [id, select] = useState(""),
    [road, find] = useState("");
  const scope = prior && period === "Previous" ? prior : data;
  const possible = locations(scope, layer);
  const rows = possible.filter(
    (r) =>
      !road ||
      [r.place?.road, r.id, r.place?.area].join(" ").toLowerCase().includes(road.toLowerCase()),
  );
  const visible = subset(rows, box, mode, km),
    selected = visible.find((r) => r.id === id);
  const study = (map: CanvasMap) =>
    install(
      map,
      visible,
      heat && layer === "Incidents",
      bounds,
      box,
      (p) => {
        change(corner ? [box[0], p] : [p, box[1]]);
        setCorner(1 - corner);
      },
      measuring || mode !== "All",
      section,
    );
  return (
    <>
      <div className="rw-actions in-layers">
        <Select
          aria-label="Geographic layer"
          value={layer}
          onChange={(e) => {
            setLayer(e.target.value);
            select("");
          }}
        >
          {[
            "Incidents",
            "Assets",
            "Condition",
            "Maintenance",
            "Inspections",
            "Recurring candidates",
          ]
            .filter((x) => x === "Incidents" || locations(data, x).length > 0)
            .map((x) => (
              <option key={x}>{x}</option>
            ))}
        </Select>
        {prior && (
          <Select aria-label="Map period" value={period} onChange={(e) => when(e.target.value)}>
            <option>Selected</option>
            <option>Previous</option>
          </Select>
        )}
        <Input
          type="search"
          aria-label="Road section"
          placeholder="Road, area or ID"
          value={road}
          onChange={(e) => find(e.target.value)}
        />
        {layer === "Incidents" && (
          <label>
            <input type="checkbox" checked={heat} onChange={(e) => toggle(e.target.checked)} />{" "}
            Density
          </label>
        )}
        <label>
          <input
            type="checkbox"
            checked={bounds}
            onChange={(e) => {
              overlay(e.target.checked);
              inspect(-1);
            }}
          />{" "}
          Study boundaries
        </label>
      </div>
      {bounds && (
        <section className="rw-stack">
          <p>
            Solid outline · demonstration region. Dashed boxes · west and east coordination areas.
            These study overlays confer no mandate.
          </p>
          <Select
            aria-label="Study road section"
            value={section}
            onChange={(e) => inspect(+e.target.value)}
          >
            <option value={-1}>Highlight a study section</option>
            {sections.map((v, i) => (
              <option key={i} value={i}>
                {v.label}
              </option>
            ))}
          </Select>
          {section >= 0 && (
            <p>
              {sections[section].label} · {distance(...sections[section].line).toFixed(2)} km
              straight line. Local grid v1 · 18 Dec 2026. No verified road alignment.
            </p>
          )}
        </section>
      )}
      <div className="in-geo">
        <div className="cw">
          <Map
            study={study}
            points={visible.map((r) => ({ ...r.place!, id: r.id, title: r.title }))}
            active={selected?.id}
            choose={(p) => select(p.id)}
          />
          {layer === "Condition" && (
            <small>
              Simulated asset observations · local study v1 · 18 Dec 2026. No verified rating or
              prediction. Missing condition remains unknown.
            </small>
          )}
          {layer === "Incidents" && heat && (
            <small>
              Light to dark blue · incident concentration at this zoom. Severity is shown on
              individual markers.
            </small>
          )}
        </div>
        <section>
          <h2>{visible.length} locations</h2>
          <small>
            {possible.filter((r) => !r.place).length} unlocated · omitted from spatial analysis
          </small>
          {selected && (
            <div role="status" className="au-event">
              <strong>{selected.title}</strong>
              <p>
                {district(selected)} · {selected.category} · {selected.state}
              </p>
              <small>
                {position(selected)
                  .map((x) => x.toFixed(4))
                  .join(", ")}{" "}
                · longitude, latitude
              </small>
              {drill && (
                <Link className="rw-link" href={pathFor(selected.kind, selected.id)}>
                  Open {selected.id}
                </Link>
              )}
            </div>
          )}
          <div className="in-list">
            {visible.map((r, i) => (
              <button
                type="button"
                key={r.id}
                className="au-row"
                aria-pressed={selected === r}
                onClick={() => select(r.id)}
              >
                <span>
                  {i + 1}. {r.road ?? r.place?.road}
                  <small>
                    {r.category} ·{" "}
                    {layer === "Condition" ? (r.place?.condition ?? "Condition unknown") : r.state}
                  </small>
                </span>
                <span>{r.kind === "incidents" ? level(r) : r.group}</span>
              </button>
            ))}
          </div>
        </section>
      </div>
      <details className="au-disclosure" onToggle={(e) => measure(e.currentTarget.open)}>
        <summary>
          Measure and compare areas · {distance(...box).toFixed(2)} km · {areaKm(box).toFixed(2)}{" "}
          km²
        </summary>
        <p>
          Approximate straight-line distance between corners and spherical rectangle area. Select
          two points on the map or use longitude and latitude below. Synthetic study areas have no
          official or survey status.
        </p>
        <div className="in-filters">
          {box.flat().map((x, i) => (
            <label key={i}>
              {i < 2 ? "A" : "B"} · {i % 2 ? "Latitude" : "Longitude"}
              <Input
                type="number"
                step="any"
                key={x}
                defaultValue={x}
                onBlur={(e) => {
                  const next: Box = structuredClone(box);
                  next[Math.floor(i / 2)][i % 2] = e.target.valueAsNumber;
                  if (next.every(insideStudy)) change(next);
                  else e.target.value = String(x);
                }}
              />
            </label>
          ))}
          <label>
            Selection
            <Select value={mode} onChange={(e) => choose(e.target.value)}>
              <option>All</option>
              <option>Rectangle</option>
              <option>Radius</option>
            </Select>
          </label>
          {mode === "Radius" && (
            <label>
              Radius from A (km)
              <Input
                type="number"
                min="0"
                step="0.1"
                value={km}
                onChange={(e) => radius(Math.max(0, +e.target.value))}
              />
            </label>
          )}
        </div>
        <div className="rw-actions">
          <Button variant="outline" onClick={() => save(box)}>
            Keep area for comparison
          </Button>
          <Button
            variant="outline"
            onClick={() => {
              change(initial);
              choose("All");
              setCorner(0);
            }}
          >
            Reset selection
          </Button>
        </div>
        <Table
          title="MET15 · positioned incident cohorts across study rectangles"
          head={["Area", "Issues", "km²", "Issues / km²", ...(prior ? ["Previous issues"] : [])]}
          rows={[box, saved].map((b, i) => [
            i ? "Kept" : "Current",
            ...density(data.created, b),
            ...(prior ? [density(prior.created, b)[0]] : []),
          ])}
        />
        <small>
          Full incident cohorts before road search. Rectangles may overlap. Density is unavailable
          below display precision. No inference about road condition.
        </small>
      </details>
      <GeographicGroups rows={visible} />
    </>
  );
}
