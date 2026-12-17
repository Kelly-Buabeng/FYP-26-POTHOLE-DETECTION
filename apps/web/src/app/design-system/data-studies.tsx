"use client";
import { useState } from "react";
import { Records, type RecordColumn } from "@/components/patterns/records";
import { ContextLayout } from "@/components/patterns/layout";
import { Timeline } from "@/components/patterns/details";
import { Chart, ChartValue, Metric } from "@/components/patterns/analytics";
import { Choice, Button } from "@/components/ui/controls";
import { MapLayout, MapTools, Marker } from "@/features/geospatial/controls";
import { Severity, Priority, Assignment } from "@/features/incidents/indicators";
import { CategoryIcon } from "@/features/reporting/category-icon";
import { EvidenceMetadata } from "@/features/reporting/controls";
import type { Incident } from "@/features/incidents/models";

type RecordExample = Pick<Incident, "title" | "id" | "categoryId" | "severity" | "stage"> & {
  road: string;
  x: number;
  y: number;
};
const rows: RecordExample[] = [
  {
    id: "1482",
    title: "Flooded road",
    categoryId: "RW05",
    severity: "Critical",
    stage: "Acknowledged",
    road: "Ring Road West",
    x: 49,
    y: 40,
  },
  {
    id: "1479",
    title: "Signal outage",
    categoryId: "RW07",
    severity: "High",
    stage: "Routed",
    road: "Castle Road",
    x: 72,
    y: 53,
  },
  {
    id: "1478",
    title: "Blocked gutter",
    categoryId: "RW04",
    severity: "Moderate",
    stage: "Assigned",
    road: "Liberation Road",
    x: 76,
    y: 25,
  },
  {
    id: "1477",
    title: "Pothole",
    categoryId: "RW01",
    severity: "Moderate",
    stage: "In progress",
    road: "Independence Ave",
    x: 35,
    y: 70,
  },
  {
    id: "1475",
    title: "Edge drop-off",
    categoryId: "RW03",
    severity: "High",
    stage: "Verified",
    road: "Ring Road West",
    x: 19,
    y: 30,
  },
];
const cols: RecordColumn<RecordExample>[] = [
  {
    id: "issue",
    label: "Incident",
    value: (r) => r.title + " " + r.road + " " + r.id,
    cell: (r) => (
      <span className="text-left">
        {r.title}
        <small className="block">
          {r.id} · {r.road}
        </small>
      </span>
    ),
  },
  {
    id: "level",
    label: "Severity",
    value: (r) => r.severity ?? "",
    sortValue: (r) => ["Minor", "Low", "Moderate", "High", "Critical"].indexOf(r.severity ?? ""),
    cell: (r) => <Severity value={r.severity} />,
  },
  { id: "state", label: "State", value: (r) => r.stage },
];
export function OperationsStudy() {
  const [selected, select] = useState(rows[0]);
  const [critical, setCritical] = useState(false);
  return (
    <ContextLayout
      panel={
        <div className="rw-stack">
          <small>Selected · INC-{selected.id}</small>
          <h2>{selected.title}</h2>
          <p>{selected.road}</p>
          <Severity value={selected.severity} />
          <Priority value={null} />
          <Assignment team={null} owner={null} />
          <Timeline
            events={[{ id: selected.id, label: selected.stage, time: "14 Dec 2026 · 09:00 GMT" }]}
          />
          <EvidenceMetadata
            evidence={{ kind: "photo", capturedAt: null, privacyState: "pending" }}
          />
        </div>
      }
    >
      <Records
        rows={critical ? rows.slice(0, 1) : rows}
        columns={cols}
        label="Incidents"
        onSelect={select}
        selected={selected.id}
        pageSize={4}
        filters={
          <Choice
            label="Critical only"
            checked={critical}
            onChange={(e) => setCritical(e.target.checked)}
          />
        }
      />
    </ContextLayout>
  );
}
const reports = [38, 48, 41, 62, 53, 45, 56];
const incidents = [19, 28, 23, 31, 37, 24, 32];
const total = (series: number[]) => series.reduce((a, b) => a + b, 0);
export function AnalysisStudy() {
  const [partial, setPartial] = useState(false);
  return (
    <div className="rw-stack">
      <div className="rw-kpis">
        <Metric
          label="Accepted reports"
          value={partial ? null : total(reports)}
          unit="reports"
          scope="7–13 Dec"
        />
        <Metric label="New incidents" value={total(incidents)} unit="incidents" scope="7–13 Dec" />
        <Metric label="Active incidents" value={286} unit="incidents" scope="14 Dec, 09:00 GMT" />
        <Metric
          label="Median backlog age"
          value={72}
          unit="hours"
          scope="280 of 286 cycles dated"
        />
      </div>
      <div className="rw-grid">
        <Chart
          title="Daily intake"
          state={partial ? "partial" : "complete"}
          meta={{
            source: "Demo office · Accra",
            period: "7–13 Dec 2026",
            kind: "Simulated",
            freshness: "14 Dec 2026 · 09:00 GMT",
            uncertainty: partial
              ? "Report counts unavailable"
              : "Volume reflects participation, not road condition.",
          }}
          legend={["Accepted reports", "New incidents"]}
          alternative={
            <table className="rw-table">
              <caption className="sr-only">Daily intake counts</caption>
              <thead>
                <tr>
                  <th>Dec</th>
                  <th>Reports</th>
                  <th>Incidents</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((v, i) => (
                  <tr key={i}>
                    <td>{i + 7}</td>
                    <td>{partial ? "Unavailable" : v}</td>
                    <td>{incidents[i]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          }
        >
          <svg
            className="w-full"
            viewBox="0 0 360 206"
            role="img"
            aria-label="Daily counts by December date. Exact values follow in the table."
          >
            {[0, 20, 40, 60, 80].map((n) => (
              <g key={n}>
                <path stroke="var(--rule)" d={"M26 " + (178 - n * 2) + "H350"} />
                <text fill="var(--muted)" fontSize="13" x="2" y={182 - n * 2}>
                  {n}
                </text>
              </g>
            ))}
            {reports.map((_, i) => (
              <text
                key={i}
                fill="var(--muted)"
                fontSize="13"
                textAnchor="middle"
                x={30 + 52 * i}
                y="200"
              >
                {7 + i}
              </text>
            ))}
            {[reports, incidents].map((values, k) =>
              partial && !k ? null : (
                <g
                  key={k}
                  stroke={k ? "var(--series-b)" : "var(--series-a)"}
                  strokeWidth={2}
                  fill="var(--surface)"
                >
                  <polyline
                    fill="none"
                    strokeDasharray={k ? "6 4" : undefined}
                    points={values.map((v, i) => [30 + 52 * i, 178 - v * 2].join(",")).join(" ")}
                  />
                  {values.map((v, i) => (
                    <circle key={i} cx={30 + 52 * i} cy={178 - v * 2} r={3.5} />
                  ))}
                </g>
              ),
            )}
          </svg>
        </Chart>
        <section className="rw-stack">
          <h2>Active incidents by severity</h2>
          <small>286 incidents · 14 Dec, 09:00 GMT</small>
          {(["Critical", "High", "Moderate", "Low", "Minor", "Unknown"] as const).map((s, i) => {
            const v = [8, 42, 112, 65, 47, 12][i];
            return (
              <div className="grid grid-cols-[6rem_1fr_3rem] gap-2 items-center text-sm" key={s}>
                {s}
                <div className="bg-panel">
                  <div
                    style={{
                      background:
                        s === "Unknown" ? "var(--edge)" : "var(--" + s.toLowerCase() + ")",
                      width: (100 * v) / 112 + "%",
                      height: "var(--s3)",
                    }}
                  />
                </div>
                <b className="text-right tabular-nums">{v}</b>
              </div>
            );
          })}
          <Choice
            label="Preview partial data"
            kind="switch"
            checked={partial}
            onChange={(e) => setPartial(e.target.checked)}
          />
          <ChartValue label="Coverage" detail="Six cycles lack valid start dates." />
        </section>
      </div>
    </div>
  );
}
export function MapStudy() {
  const [selected, select] = useState(rows[0]);
  const [show, toggle] = useState(true);
  const [zoom, setZoom] = useState(1);
  const point = (v: number) => 50 + (v - 50) * zoom + "%";
  return (
    <MapLayout
      attribution="Fictional geometry · Roadwatch Ghana"
      legend={
        <>
          <Severity value="Critical" />
          <Severity value="High" />
          <Severity value="Moderate" />
        </>
      }
      controls={
        <MapTools
          onZoom={(d) => setZoom((v) => Math.min(1.2, Math.max(0.8, v + d * 0.1)))}
          layers={[{ label: "Incident markers", visible: show, toggle: () => toggle(!show) }]}
        />
      }
      list={
        <div className="rw-stack">
          <h2>5 incidents</h2>
          <small>{selected.title} · Approximate location</small>
          {rows.map((r) => (
            <Button
              variant={r.id === selected.id ? "primary" : "outline"}
              key={r.id}
              onClick={() => select(r)}
              aria-pressed={r.id === selected.id}
            >
              <CategoryIcon id={r.categoryId} />
              <span>
                {r.title} · {r.severity}
                <br />
                {r.road}
              </span>
            </Button>
          ))}
          <div className="rw-actions">
            <Marker
              label="Show all"
              mark={{ count: 5 }}
              onSelect={() => setZoom(1)}
              selected={false}
            />
            Reset view
          </div>
        </div>
      }
    >
      <svg
        viewBox="0 0 650 540"
        preserveAspectRatio="none"
        style={{ transform: "scale(" + zoom + ")" }}
        aria-hidden
      >
        <defs>
          <pattern id="blocks" width="97" height="74" patternUnits="userSpaceOnUse">
            <rect width="97" height="74" fill="var(--road)" />
            <path fill="var(--land)" d="M3 3h54v68H3zm59 0h32v38H62zm0 43h32v25H62z" />
            <path
              fill="var(--block)"
              d="M9 9h14v11H9zm20 0h23v10H29zM10 30h36v9H10zm0 18h18v18H10zm28 0h14v13H38zm30-37h16v24H68zm-1 40h22v9H67z"
            />
          </pattern>
          <path
            id="roads"
            d="M-10 116L318 218Q404 231 460 283T670 343M-10 534L231 382 318 218 268-8M350 623L471 281 512 124 660 50M-12 266L340 105 590-19M88-20L122 161 150 324 275 488 262 610M-10 356L231 382 432 406 663 470M604-30L565 230 623 630"
          />
        </defs>
        <rect
          x="-200"
          y="-200"
          width="1100"
          height="1100"
          fill="url(#blocks)"
          transform="rotate(17 300 180)"
        />
        <path
          fill="var(--park)"
          d="M20 12l102 21-19 74-90-25zM343 242l76 37-36 93-110-21zM491 411l60 17-14 43-61-15z"
        />
        <path
          stroke="var(--water)"
          strokeWidth="25"
          fill="none"
          d="M-20 423Q65 380 118 453T305 496 680 565"
        />
        <path
          stroke="var(--boundary)"
          strokeWidth="2"
          strokeDasharray="7 6"
          fill="none"
          d="M-10 218L193 287 356 1"
        />
        <use href="#roads" stroke="var(--block)" strokeWidth="17" fill="none" />
        <use href="#roads" stroke="var(--road)" strokeWidth="14" fill="none" />
      </svg>
      {show &&
        rows.map((r) => (
          <div key={r.id} style={{ position: "absolute", left: point(r.x), top: point(r.y) }}>
            <Marker
              label={r.title}
              mark={{
                category: r.categoryId,
                severity: r.severity,
                uncertain: selected.id === r.id,
              }}
              onSelect={() => select(r)}
              selected={r.id === selected.id}
            />
          </div>
        ))}
    </MapLayout>
  );
}
