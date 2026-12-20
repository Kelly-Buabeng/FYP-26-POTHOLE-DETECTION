"use client";
import { useState } from "react";
import Link from "next/link";
import dynamic from "next/dynamic";
import { Select } from "@/components/ui/controls";
import { Panel } from "@/components/ui/overlays";
import { modules, pathFor, type Item } from "./domain";
import "@/features/citizen/citizen.css";
const Map = dynamic(() => import("@/features/citizen/map"), { ssr: false });
export default function MapView({ rows }: { rows: Item[] }) {
  const [search, setSearch] = useState(""),
    [category, setCategory] = useState("");
  const [layer, change] = useState("incidents"),
    [area, setArea] = useState(""),
    [level, setLevel] = useState(""),
    [selected, choose] = useState(""),
    [sheet, setSheet] = useState(false);
  const all = rows.filter(
    (r) => r.place && ["incidents", "assets", "inspections", "maintenance"].includes(r.kind),
  );
  const list = all.filter(
    (r) =>
      r.kind === layer &&
      (!category || r.place?.category === category) &&
      [r.title, r.place?.road, r.id]
        .join(" ")
        .toLowerCase()
        .includes(search.trim().toLowerCase()) &&
      (!area || r.place?.area === area) &&
      (!level || r.place?.severity === level),
  );
  const item = list.find((r) => r.id === selected);
  function select(id: string) {
    choose(id);
    if (matchMedia("(max-width: 760px)").matches) setSheet(true);
  }
  const detail = item && (
    <div className="rw-stack">
      <strong>
        {item.title} · {item.state}
      </strong>
      <p>
        {item.place?.road} ·{" "}
        {item.place?.accuracy ? "± " + item.place.accuracy + " m" : "Unknown accuracy"}
      </p>
      <Link className="rw-link" href={pathFor(item.kind, item.id)}>
        Open record
      </Link>
    </div>
  );
  return (
    <>
      <h1>Operational map</h1>
      <div className="au-controls">
        <label>
          Find location
          <input
            className="rw-input"
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        {(
          [
            ["Layer", layer, change, Array.from(new Set(all.map((r) => r.kind)))],
            [
              "Category",
              category,
              setCategory,
              Array.from(new Set(all.map((r) => r.place!.category))),
            ],
            ["Area", area, setArea, Array.from(new Set(all.map((r) => r.place!.area)))],
            [
              "Severity",
              level,
              setLevel,
              Array.from(new Set(all.map((r) => r.place!.severity ?? "Unknown"))),
            ],
          ] as const
        ).map(([label, value, set, options]) => (
          <label key={label}>
            {label}
            <Select
              value={value}
              onChange={(e) => {
                set(e.target.value);
                choose("");
              }}
            >
              {label !== "Layer" && <option value="">All</option>}
              {options.map((v) => (
                <option value={v} key={v}>
                  {label === "Layer" ? modules[v as Item["kind"]][0] : v}
                </option>
              ))}
            </Select>
          </label>
        ))}
      </div>
      <small>
        Approximate locations · {list.length} mapped ·{" "}
        {rows.filter((r) => r.kind === layer && !r.place).length} without coordinates. Severity
        describes the related issue. × indicates a cluster.
      </small>
      <div className="au-split">
        <div className="cw">
          <Map
            points={list.map((r) => ({ ...r.place!, id: r.id, title: r.title }))}
            active={item?.id}
            choose={(p) => select(p.id)}
          />
        </div>
        <section>
          {detail}
          <h2>Location list</h2>
          <div className="au-locations">
            {list.map((r, i) => (
              <button
                className="au-row"
                key={r.id}
                aria-pressed={selected === r.id}
                onClick={() => select(r.id)}
              >
                <span>
                  {i + 1}. {r.title}
                  <small>
                    {r.place!.category} · {r.place!.road}
                  </small>
                </span>
                <span>{r.place!.severity}</span>
              </button>
            ))}
          </div>
        </section>
      </div>
      {item && (
        <Panel
          open={sheet}
          onOpenChange={setSheet}
          title="Selected location"
          kind="sheet"
          description="Simulated geometry"
          trigger={<button className="rw-link">Location details</button>}
        >
          {detail}
        </Panel>
      )}
    </>
  );
}
