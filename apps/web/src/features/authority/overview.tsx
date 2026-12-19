"use client";
import dynamic from "next/dynamic";
import Link from "next/link";
import { useState } from "react";
import { SlidersHorizontal, Map as MapIcon } from "lucide-react";
import { Button, Select } from "@/components/ui/controls";
import type { Snapshot } from "./service";
import { allowed, modules, pathFor, severity, type Module, type Item } from "./domain";
import { measures, overdue, distribution } from "./metrics";
import type { MockSession } from "@/features/authentication/models";
const Chart = dynamic(() => import("./intake-chart"), {
  ssr: false,
  loading: () => <div className="au-chart">Loading chart…</div>,
});
export function Summary({ items }: { items: [string, number | string | null, string, string?][] }) {
  return (
    <dl className="au-kpis">
      {items.map(([label, value, hint, href]) => (
        <div key={label}>
          <dt>{href ? <Link href={href}>{label}</Link> : label}</dt>
          <dd>{value ?? "—"}</dd>
          <dd>{hint}</dd>
        </div>
      ))}
    </dl>
  );
}
export function Bars({ entries, total }: { entries: [string, number][]; total: number }) {
  return (
    <div className="au-bars">
      {entries.map(([label, count]) => (
        <div key={label}>
          <span>{label}</span>
          <i aria-hidden>
            <i
              style={{
                width: (count * 100) / Math.max(1, total) + "%",
                background: severity.some((s) => s === label)
                  ? "var(--" + label.toLowerCase() + ")"
                  : "var(--series-b)",
              }}
            />
          </i>
          <b>{count}</b>
        </div>
      ))}
    </div>
  );
}
export function ShortList({ rows }: { rows: Item[] }) {
  return rows.length ? (
    <ul>
      {rows.slice(0, 7).map((r) => (
        <li key={r.id}>
          <Link className="au-row" href={pathFor(r.kind, r.id)}>
            <span>
              <strong>{r.title}</strong>
              <small>
                {r.id} · {r.road || r.group}
              </small>
            </span>
            <span>
              {r.state}
              <small>{r.due ?? r.day}</small>
            </span>
          </Link>
        </li>
      ))}
    </ul>
  ) : (
    <p>No matching records in scope.</p>
  );
}
export function Overview({
  data,
  session: s,
  nav,
}: {
  data: Snapshot;
  session: MockSession;
  nav: Module[];
}) {
  const [period, setPeriod] = useState(7),
    [area, setArea] = useState(""),
    [category, setCategory] = useState(""),
    [mine, setMine] = useState(false),
    [show, toggle] = useState(false);
  const incidents = data.rows.filter((r) => r.kind === "incidents");
  const list = incidents.filter(
    (r) =>
      (!area || r.group === area) &&
      (!category || r.category === category) &&
      (!mine || r.assigned.includes(s.identity.id)),
  );
  const values = measures(data, list, period, !!area || !!category || mine);
  const open = values.open,
    critical = open.filter((r) => (r.assessed ?? r.place?.severity) === "Critical");
  const analytics =
    allowed(s, "analytics.view") && nav.includes("incidents") && !nav.includes("verification");
  const assigned = data.rows.filter((r) => r.assigned.includes(s.identity.id));
  const first = nav.includes("verification")
    ? "verification"
    : nav.find((k) => !["maps", "audit", "schedule"].includes(k));
  const focus = first ? data.rows.filter((r) => r.kind === first) : [];
  const heading = analytics
    ? "Operations overview"
    : first
      ? modules[first][0] + " overview"
      : "My workspace";
  const base = "/authority/incidents";
  const tasks = data.rows.filter((r) => r.kind !== "incidents" && overdue(r));
  return (
    <>
      <div className="au-title">
        <div>
          <h1>{heading}</h1>
          <small>
            Simulated data ·{" "}
            {new Date(data.stamp).toLocaleString("en-GH", {
              day: "numeric",
              month: "short",
              year: "numeric",
              hour: "2-digit",
              minute: "2-digit",
              timeZone: "Africa/Accra",
            })}{" "}
            GMT
          </small>
        </div>
        {analytics && (
          <div className="rw-actions">
            <label className="au-area">
              <MapIcon size={17} />
              <Select aria-label="Area" value={area} onChange={(e) => setArea(e.target.value)}>
                <option value="">Accra</option>
                {Array.from(new Set(incidents.map((r) => r.group))).map((g) => (
                  <option key={g}>{g}</option>
                ))}
              </Select>
            </label>
            <Button aria-expanded={show} variant="outline" onClick={() => toggle(!show)}>
              <SlidersHorizontal size={17} /> Filters
            </Button>
          </div>
        )}
      </div>
      {analytics ? (
        <>
          {show && (
            <div className="au-controls">
              <label>
                Intake period
                <Select value={period} onChange={(e) => setPeriod(Number(e.target.value))}>
                  {[3, 7, 9].map((n) => (
                    <option key={n} value={n}>
                      {n} days
                    </option>
                  ))}
                </Select>
              </label>
              <label>
                Category
                <Select value={category} onChange={(e) => setCategory(e.target.value)}>
                  <option value="">All categories</option>
                  {Array.from(new Set(incidents.map((r) => r.category))).map((g) => (
                    <option key={g}>{g}</option>
                  ))}
                </Select>
              </label>
              <label>
                <input type="checkbox" checked={mine} onChange={(e) => setMine(e.target.checked)} />{" "}
                My assignments only
              </label>
            </div>
          )}
          <Summary
            items={[
              [
                "Accepted reports",
                values.reports,
                values.reports === null
                  ? "Unavailable for this scope"
                  : "Previous period · " + values.previous.reports,
              ],
              ["New incidents", values.issues, "Previous period · " + values.previous.issues, base],
              [
                "Active incidents",
                open.length,
                "At 18 Dec · unique issues",
                base + "?state=Active",
              ],
              [
                "Median backlog age",
                values.age === null ? null : values.age + " d",
                open.length + " active cases",
              ],
            ]}
          />
          <div className="au-split">
            <section>
              <h2>Daily intake</h2>
              <div className="au-key">
                <span>Accepted reports</span>
                <span>New incidents</span>
              </div>
              <Chart values={values.current} />
              <details>
                <summary>Daily counts · {values.current[0].day.slice(-2)}–18 Dec 2026</summary>
                <table className="rw-table">
                  <thead>
                    <tr>
                      <th>Day</th>
                      <th>Reports</th>
                      <th>Incidents</th>
                    </tr>
                  </thead>
                  <tbody>
                    {values.current.map((t) => (
                      <tr key={t.day}>
                        <td>{t.day}</td>
                        <td>{t.reports ?? "Unavailable"}</td>
                        <td>{t.issues}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </details>
            </section>
            <section>
              <h2>Active incidents by severity</h2>
              <small>{open.length} incidents · 18 Dec 2026</small>
              <Bars
                entries={[...severity]
                  .reverse()
                  .concat([])
                  .map(
                    (level) =>
                      [
                        level,
                        open.filter((r) => (r.assessed ?? r.place?.severity) === level).length,
                      ] as [string, number],
                  )
                  .concat([
                    ["Unknown", open.filter((r) => !(r.assessed ?? r.place?.severity)).length],
                  ])}
                total={open.length}
              />
            </section>
          </div>
          <section>
            <div className="rw-between">
              <h2>Critical incidents</h2>
              <Link className="rw-link" href={base + "?severity=Critical&state=Active"}>
                View all in office →
              </Link>
            </div>
            <ShortList rows={critical} />
          </section>
          <Summary
            items={[
              ["Verified issues", list.filter((r) => r.verified).length, "In selected scope"],
              [
                "Awaiting acknowledgement",
                open.filter((r) => r.state === "Routed").length,
                "Routed",
              ],
              ["Median response", values.ack, "Days · dated acknowledgements"],
              ["Median resolution", values.resolution, "Days · dated closures"],
            ]}
          />
          <div className="au-split">
            <section>
              <h2>Backlog by area</h2>
              <Bars entries={distribution(open, (r) => r.group)} total={open.length} />
            </section>
            <section>
              <h2>Overdue incidents</h2>
              <ShortList rows={open.filter(overdue)} />
            </section>
          </div>
        </>
      ) : (
        <>
          <Summary
            items={[
              ["In scope", focus.length, first ? modules[first][0] : "Records"],
              ["Assigned to me", assigned.length, "Across modules"],
              ["Past due", tasks.length, "Dated responsibilities"],
              ["Recent actions", data.history.length, "This simulation"],
            ]}
          />
          <ShortList rows={focus} />
        </>
      )}
      <div className="au-split">
        <section>
          <h2>My assignments</h2>
          <ShortList rows={assigned} />
        </section>
        <section>
          <h2>Office workload</h2>
          {nav
            .filter((k) => !["maps", "audit", "schedule"].includes(k))
            .map((k) => (
              <Link className="au-row" key={k} href={pathFor(k)}>
                {modules[k][0]}
                <strong>{data.rows.filter((r) => r.kind === k).length}</strong>
              </Link>
            ))}
        </section>
      </div>
      <section>
        <h2>Recent activity</h2>
        {data.history.length ? (
          data.history.slice(0, 5).map((e) => (
            <p key={e.id}>
              {e.action} · {e.record} · {e.at.slice(11, 16)} GMT
            </p>
          ))
        ) : (
          <p>No decisions recorded this session.</p>
        )}
      </section>
    </>
  );
}
