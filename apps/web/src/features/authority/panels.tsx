import { useState } from "react";
import Link from "next/link";
import dynamic from "next/dynamic";
import { Select, Button, Input } from "@/components/ui/controls";
import { Summary, Bars } from "./overview";
import { type Item, pathFor } from "./domain";
import { type Analysis, type Measure, type Domain, format } from "./analysis";
import { definitions } from "./definitions";
import { level, district, type Criteria, previous, scopeLabel } from "./filters";
import { days, distribution, intervals, median, percent } from "./metrics";
const Chart = dynamic(() => import("./intake-chart"), {
  ssr: false,
  loading: () => <div className="au-chart">Loading chart…</div>,
});
export function Table({
  head,
  rows,
  title,
}: {
  head: string[];
  rows: (string | number)[][];
  title: string;
}) {
  return (
    <div className="in-table" role="region" aria-label={title} tabIndex={0}>
      <table>
        <caption>{title}</caption>
        <thead>
          <tr>
            {head.map((h) => (
              <th key={h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {row.map((v, j) =>
                j ? (
                  <td key={j}>{v}</td>
                ) : (
                  <th key={j} scope="row">
                    {v}
                  </th>
                ),
              )}
            </tr>
          ))}
        </tbody>
      </table>
      {!rows.length && <p>No eligible records.</p>}
    </div>
  );
}
export function Trend({ data }: { data: Analysis }) {
  const reports = data.daily.some((r) => r.reports !== null);
  return (
    <section>
      <h2>Daily intake</h2>
      <div className="au-key">
        <span>{reports ? "Accepted reports" : "Reports unavailable"}</span>
        <span>New incidents</span>
      </div>
      <Chart values={data.daily} />
      <details>
        <summary>Daily counts · {data.daily.length} days</summary>
        <Table
          title="Daily intake in GMT"
          head={["Date", "Reports", "Incidents"]}
          rows={data.daily.map((r) => [r.day, r.reports ?? "—", r.issues])}
        />
      </details>
    </section>
  );
}
function Plot({ chart }: { chart: Analysis["charts"][number] }) {
  const n = chart.entries.reduce((sum, [, count]) => sum + count, 0);
  return (
    <section>
      <h2>{chart.title}</h2>
      {n ? (
        <>
          <small>{n} records · share of group</small>
          <Bars entries={chart.entries.slice(0, 7)} total={n} />
          {chart.entries.length > 7 && (
            <details>
              <summary>All groups</summary>
              <Table title={chart.title} head={["Group", "Count"]} rows={chart.entries} />
            </details>
          )}
        </>
      ) : (
        <p>No eligible records.</p>
      )}
    </section>
  );
}
export function MetricTable({
  measures,
  prior,
  c,
}: {
  measures: Measure[];
  prior?: Analysis;
  c: Criteria;
}) {
  return (
    <>
      <Table
        title="Measures and coverage"
        head={["Measure", "Selected", ...(prior ? ["Previous"] : []), "Unit", "Eligibility"]}
        rows={measures.map((m) => {
          const old = prior?.measures.find((t) => t.label === m.label);
          return [m.label, format(m), ...(prior ? [old ? format(old) : "—"] : []), m.unit, m.basis];
        })}
      />
      <small>
        — Unavailable or no eligible base. Stock uses the end date.
        {prior && " Previous period · " + scopeLabel(previous(c))}
      </small>
    </>
  );
}
export function Highlights({
  data,
  prior,
  k,
  c,
}: {
  data: Analysis;
  prior?: Analysis;
  k: Domain;
  c: Criteria;
}) {
  const intake = ["executive", "participation", "comparison"].includes(k);
  const first = data.charts[0],
    second = data.charts[1];
  return (
    <>
      <Summary
        items={data.measures.slice(0, 4).map((m) => {
          const old = prior?.measures.find((t) => t.label === m.label);
          return [
            m.label,
            format(m),
            old && old.value !== null ? "Previous · " + format(old) : m.basis,
          ];
        })}
      />
      {k === "comparison" && <Comparison data={data} prior={prior} />}
      <div className="au-split">
        {intake ? <Trend data={data} /> : <Plot chart={first} />}
        <Plot chart={intake ? first : second} />
      </div>
      {k === "incidents" && <Trend data={data} />}{" "}
      {k === "moderation" && (
        <p>
          Human decisions only. The pothole preview has no evaluated model. Confidence does not
          measure accuracy or severity.
        </p>
      )}
      <div className="in-grid">
        {data.charts.slice(intake ? 1 : 2).map((chart) => (
          <Plot key={chart.title} chart={chart} />
        ))}
      </div>
      <MetricTable measures={data.measures} prior={prior} c={c} />
      <details className="au-disclosure">
        <summary>Metric definitions and limitations</summary>
        <p>
          Draft definitions · simulation v1 · day precision. The current association and location
          apply across both windows. Historical stocks require dated snapshots. P90 uses nearest
          rank. Timing excludes missing or negative intervals.
        </p>
        {Object.entries(definitions).map(([id, [name, calc, rules]]) => (
          <details key={id}>
            <summary>
              {id} · {name}
            </summary>
            <p>{calc}</p>
            <small>{rules}</small>
          </details>
        ))}
      </details>
    </>
  );
}
function Comparison({ data, prior }: { data: Analysis; prior?: Analysis }) {
  const [mode, set] = useState("Office");
  const group = (r: Item) => (mode === "Office" ? (r.desk ?? "Unassigned") : district(r));
  const groups = Array.from(new Set([...data.created, ...(prior?.created ?? [])].map(group)));
  return (
    <section>
      <div className="au-title">
        <h2>Compare portfolios</h2>
        <Select aria-label="Compare by" value={mode} onChange={(e) => set(e.target.value)}>
          <option>Office</option>
          <option>District</option>
        </Select>
      </div>
      <Table
        title="Incident cohorts by creation date"
        head={[mode, "New", "Previous", "Critical / new", "Acknowledged", "Median wait (d)"]}
        rows={groups.map((g) => {
          const list = data.created.filter((r) => group(r) === g),
            times = intervals(list, (r) => r.ack);
          return [
            g,
            list.length,
            prior ? prior.created.filter((r) => group(r) === g).length : "—",
            list.length
              ? percent(list.filter((r) => level(r) === "Critical").length, list.length) + "%"
              : "—",
            times.length,
            median(times) ?? "—",
          ];
        })}
      />
      <p>
        Only the delegated study portfolio is visible. Coverage, workload, missing locations and
        reporting activity vary. These cohorts cannot establish relative performance.
      </p>
    </section>
  );
}
export function Explore({ rows, drill }: { rows: Item[]; drill: boolean }) {
  const [size, more] = useState(8),
    [term, set] = useState("");
  if (!drill) return <p>Opening underlying records requires a separate drilldown grant.</p>;
  const list = rows.filter((r) =>
    [r.id, r.title, r.state, r.road].join(" ").toLowerCase().includes(term.toLowerCase()),
  );
  return (
    <section className="in-explore">
      <div className="au-title">
        <h2>Supporting records · {list.length}</h2>
        <Input
          type="search"
          placeholder="Find a record"
          aria-label="Find a record"
          value={term}
          onChange={(e) => set(e.target.value)}
        />
      </div>
      {list.slice(0, size).map((r) => (
        <Link className="au-row" href={pathFor(r.kind, r.id)} key={r.id}>
          <span>
            <strong>{r.title}</strong>
            <small>
              {r.id} · {r.road ?? r.group}
            </small>
          </span>
          <span>
            {r.state}
            <small>{r.day}</small>
          </span>
        </Link>
      ))}
      {list.length > size && (
        <Button variant="outline" onClick={() => more(size + 12)}>
          Show more records
        </Button>
      )}
    </section>
  );
}
export function Scenario({
  data,
  decision,
  drill,
}: {
  data: Analysis;
  decision: boolean;
  drill: boolean;
}) {
  const [h, set] = useState(14),
    [extra, add] = useState(1),
    [topic, pick] = useState("Backlog");
  const completed = data.rows.filter(
    (r) => r.kind === "incidents" && r.resolved && data.daily.some((d) => d.day === r.resolved),
  ).length;
  const n = data.created.length,
    base = data.open.length;
  const options = [
    [
      "Critical maintenance",
      data.open.filter((r) => level(r) === "Critical"),
      "Check safety and responsibility before allocating a crew.",
    ],
    [
      "Preventive inspection",
      data.repeats,
      "Investigate multiple linked issues in the field before assuming recurrence.",
    ],
    [
      "Resource allocation",
      data.working.filter((r) => r.state === "Awaiting resources"),
      "Check availability and reservations before moving equipment.",
    ],
    [
      "Scheduling alternatives",
      data.working.filter((r) => !!r.due && days(r.due) > 0),
      "Review missed dates and dependencies with the assigned team.",
    ],
    [
      "Operational exceptions",
      data.open.filter((r) => !r.ack || r.transfer),
      "Confirm acknowledgement or handover with the receiving office.",
    ],
  ] as const;
  const estimate = (delta: number) =>
    Math.max(0, base + Math.round((h * (n - completed)) / data.daily.length) - delta);
  const arrivals = data.rows.filter(
    (r) => r.kind === "maintenance" && data.daily.some((d) => d.day === r.day),
  );
  const demand =
    topic === "Resource demand"
      ? arrivals.filter(
          (r) =>
            (r.allocations && Object.keys(r.allocations).length) ||
            r.state === "Awaiting resources",
        )
      : arrivals;
  const projected = Math.round((h * demand.length) / data.daily.length);
  if (decision)
    return (
      <>
        <h2>Review opportunities</h2>
        <p>
          Simulated suggestions · authorized human review required. No ranking, scheduling or
          allocation is applied.
        </p>
        {options.map(([title, rows, reason]) => (
          <details key={title} className="au-disclosure" open={title === "Critical maintenance"}>
            <summary>
              {title} · {rows.length}
            </summary>
            <p>{reason}</p>
            <Explore rows={rows} drill={drill} />
          </details>
        ))}
      </>
    );
  return (
    <section className="rw-stack">
      <h2>Simulated outlook</h2>
      <p>
        Illustrative scenarios only · no trained model, validation, prediction interval or accuracy
        estimate is available.
      </p>
      <div className="rw-actions">
        <Select aria-label="Scenario topic" value={topic} onChange={(e) => pick(e.target.value)}>
          {[
            "Backlog",
            "Maintenance demand",
            "Resource demand",
            "Deterioration",
            "Defect recurrence",
            "Road condition",
          ].map((x) => (
            <option key={x}>{x}</option>
          ))}
        </Select>
        <Select aria-label="Forecast horizon" value={h} onChange={(e) => set(+e.target.value)}>
          {[7, 14, 28].map((x) => (
            <option key={x} value={x}>
              {x} days
            </option>
          ))}
        </Select>
      </div>
      {topic === "Backlog" ? (
        <>
          <label>
            Additional resolutions over the horizon
            <Input
              type="number"
              min="0"
              max={estimate(0)}
              value={extra}
              onChange={(e) => add(Math.max(0, Math.floor(+e.target.value)))}
            />
          </label>
          <Summary
            items={[
              ["Active now", base, "Simulated stock"],
              ["Baseline", estimate(0), h + " days"],
              ["Alternative", estimate(extra), "Extra resolutions"],
              ["Difference", estimate(extra) - estimate(0), "Incidents"],
            ]}
          />
          <p>
            Scenario v1 carries forward {n} arrivals and {completed} verified resolutions per{" "}
            {data.daily.length} days. Rounded counts assume steady flow, no transfers or reopening
            and sufficient staff. Backlog cannot fall below zero.
          </p>
        </>
      ) : (
        <>
          <h3>{topic} · inputs for review</h3>
          {["Maintenance demand", "Resource demand"].includes(topic) && (
            <>
              <p>
                Simulation v1 · {h} days after the study cutoff. Carry forward the selected rate of{" "}
                {topic === "Resource demand"
                  ? "orders with reservations or resource holds"
                  : "new orders"}
                . Capacity, seasonal variation and effort are unknown.
              </p>
              {arrivals.length ? (
                <Table
                  title="Illustrative demand · additional orders"
                  head={["Assumption", "Source orders", "Simulated orders"]}
                  rows={[
                    ["No new arrivals", demand.length, 0],
                    ["Steady intake", demand.length, projected],
                  ]}
                />
              ) : (
                <p>No eligible order sample. Projection unavailable.</p>
              )}
            </>
          )}

          <p>
            {topic === "Maintenance demand" || topic === "Resource demand"
              ? "If no new work arrives, compare the open workload with a plan to finish all dated orders in the horizon. Capacity and resource-hours are unverified."
              : "No comparable engineering series or approved recurrence window. Review repeated observations before estimating future condition."}
          </p>
          <Table
            title="Current obligations and observations"
            head={["Input", "Count"]}
            rows={[
              ["Open orders", data.working.length],
              [
                "Due within horizon",
                data.working.filter((r) => r.due && days(r.due) <= 0 && days(r.due) >= -h).length,
              ],
              ["Multiple issues on asset", data.repeats.length],
            ]}
          />
        </>
      )}
    </section>
  );
}
export function GeographicGroups({ rows }: { rows: Item[] }) {
  return <Plot chart={{ title: "Selected by district", entries: distribution(rows, district) }} />;
}
