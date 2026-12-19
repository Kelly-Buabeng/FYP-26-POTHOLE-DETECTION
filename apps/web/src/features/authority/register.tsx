"use client";
import { Portfolio } from "./context";
import Link from "next/link";
import dynamic from "next/dynamic";
import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { Records } from "@/components/patterns/records";
import { Select, Button } from "@/components/ui/controls";
import { CategoryIcon } from "@/features/reporting/category-icon";
import { operations, root } from "./actions";
import { Summary, Bars, ShortList } from "./overview";
import { repairCost, days, distribution, median, overdue } from "./metrics";
import { Review } from "./review";
import { active, allowed, modules, pathFor, type Item, type Module, type History } from "./domain";
import type { Command, Snapshot } from "./service";
import type { MockSession } from "@/features/authentication/models";
import { Decision } from "./decision";
const AuditExport = dynamic(() => import("./audit-export"));
const MapView = dynamic(() => import("./map-view"), {
  ssr: false,
  loading: () => <p role="status">Preparing map…</p>,
});
type Props = {
  module: Exclude<Module, "intelligence" | "reports">;
  session: MockSession;
  data: Snapshot;
  id: string;
  perform: (command: Command) => void;
};
const cost = (value: number) =>
  new Intl.NumberFormat("en-GH", { style: "currency", currency: "GHS" }).format(value);
function Context({ rows, k, session }: { rows: Item[]; k: Module; session: MockSession }) {
  const counted = rows.filter((r) => r.closed),
    available = rows.filter((r) => r.state === "Available"),
    done = rows.filter((r) => r.state === "Verified");
  const mean = repairCost(done),
    dates = done.filter((r) => r.originalDue && r.actualFinish),
    spend = rows.filter((r) => r.cost != null);
  const details: [string, number | string | null, string][] =
    k === "maintenance" || k === "schedule"
      ? [
          ["Orders", rows.length, "In scope"],
          ["Verified repairs", done.length, "Independent check"],
          ["Past due", rows.filter(overdue).length, "Open orders"],
          [
            "On time",
            dates.length
              ? dates.filter((r) => r.actualFinish! <= r.originalDue!).length + " / " + dates.length
              : null,
            "Against original schedule",
          ],
        ]
      : k === "resources"
        ? [
            ["Resources", rows.length, "Listed"],
            ["Available", available.length, "Marked available"],
            [
              "At capacity",
              available.filter((r) => r.used === r.quantity).length,
              "Fully allocated",
            ],
            ["Unavailable", rows.length - available.length, "Check scheduling"],
          ]
        : k === "verification"
          ? [
              ["Submissions", rows.length, "Assigned review scope"],
              [
                "Under verification",
                rows.filter((r) => r.state === "Under verification").length,
                "Open reviews",
              ],
              ["Rejected", rows.filter((r) => r.state === "Rejected").length, "Human decisions"],
              ["Appeals", rows.filter((r) => r.state === "Appealed").length, "Pending review"],
            ]
          : [
              ["Records", rows.length, "Filtered scope"],
              [
                "Assigned to me",
                rows.filter((r) => r.assigned.includes(session.identity.id)).length,
                "Current identity",
              ],
              ["Past due", rows.filter(overdue).length, "Dated records"],
              [
                k === "inspections" ? "Open findings" : "States",
                k === "inspections"
                  ? rows.filter((r) => r.state === "Finding open").length
                  : new Set(rows.map((r) => r.state)).size,
                "In selection",
              ],
            ];
  return (
    <>
      <Summary items={details} />
      {(k === "maintenance" || k === "schedule") && (
        <p className="au-sub">
          Median lead time ·{" "}
          {counted.length
            ? median(counted.map((r) => days(r.day, r.closed))) + " days"
            : "unavailable"}
          {allowed(session, "resource_costs.view") && (
            <>
              {" "}
              · Recorded expenditure{" "}
              {spend.length ? cost(spend.reduce((n, r) => n + r.cost!, 0)) : "unknown"} across{" "}
              {spend.length} of {rows.length} orders · Mean per verified repair{" "}
              {mean != null ? cost(mean) : "unavailable"}
            </>
          )}
        </p>
      )}
      <details className="au-disclosure">
        <summary>Workload and exceptions</summary>
        <div className="au-split">
          <section>
            <h2>Current status</h2>
            <Bars entries={distribution(rows, (r) => r.state)} total={rows.length} />
          </section>
          <section>
            <h2>{k === "incidents" ? "Backlog age" : "By responsibility"}</h2>
            <Bars
              entries={
                k === "incidents"
                  ? distribution(rows.filter(active), (r) =>
                      days(r.day) < 7
                        ? "Under 7 days"
                        : days(r.day) < 14
                          ? "7–13 days"
                          : "14+ days",
                    )
                  : distribution(rows, (r) => r.assigned.join(", ") || r.group)
              }
              total={rows.length}
            />
          </section>
        </div>
        <small>
          Counts reflect register filters before text search. Age bands are descriptive. Missing
          dates are excluded from performance calculations.
        </small>
      </details>
    </>
  );
}
function Trail({ events }: { events: History[] }) {
  return (
    <section>
      <h2>Decision history</h2>
      <small>Simulated office events · trusted audit storage pending</small>
      {events.length ? (
        <ol>
          {events.map((e) => (
            <li key={e.id} className="au-event">
              <strong>
                {e.action} · {e.record}
              </strong>
              <p>
                {e.before} → {e.after} · v{e.version}
              </p>
              <p>{e.reason}</p>
              <small>
                {e.actor} · {e.at} · {e.scope} · {e.policy}
              </small>
            </li>
          ))}
        </ol>
      ) : (
        <p>No visible changes since the initial snapshot.</p>
      )}
    </section>
  );
}
function Facts({ item: r, rows }: { item: Item; rows: Item[] }) {
  const links = rows.filter((v) => r.links.includes(v.id)),
    p = r.place;
  const entries: [string, string | number | undefined | null][] = [
    ["Reference", r.id],
    ["Record version", r.version],
    ["Responsible office", r.desk],
    ["Exchange", r.slip],
    ["Transfer or loan", r.transfer],
    ["Borrowed units", r.borrowed],
    ["Quality assessment", r.quality],
    ["Membership", r.blocked ? "Access withheld until reissue" : undefined],
    ["Safety concern", r.safety],
    ["Reports with declared evidence", r.evidenceCount],
    ["Status", r.state],
    ["Group", r.group],
    ["Assigned", r.assigned.join(", ") || "Unassigned"],
    ["Recorded", r.day],
    ["Due", r.due],
    ["Dependency", r.dependency],
    ["Location", r.road ?? p?.road],
    [
      "Position",
      p
        ? p.lat.toFixed(4) +
          ", " +
          p.lng.toFixed(4) +
          " · simulated · " +
          (p.accuracy ? "+/− " + p.accuracy + " m" : "accuracy unknown")
        : undefined,
    ],
    ["Category", r.category],
    [
      "Severity",
      r.kind === "incidents"
        ? (r.assessed ?? p?.severity ?? r.source ?? "Not assessed")
        : undefined,
    ],
    ["Priority", r.priority],
    [
      "Safety",
      r.kind === "incidents"
        ? (r.assessed ?? p?.severity) === "Critical"
          ? "Urgent review"
          : "Confirm in field"
        : undefined,
    ],
    ["Original observation", r.original],
    ["Evidence review status", r.evidenceStatus],
    ["Report pattern", r.trust],
    ["Restriction review", r.restriction],
    ["Required resources", r.demand],
    [
      "Allocation",
      r.allocations
        ? Object.entries(r.allocations)
            .map(([id, n]) => id + " × " + n)
            .join(", ")
        : undefined,
    ],
    [r.kind === "policies" ? "Simulation cohort" : "Associated reports", r.submitted],
    ["Unique sources", r.unique],
    ["Estimate", r.amount != null && r.kind === "maintenance" ? cost(r.amount) : undefined],
    ["Recorded expense", r.cost != null ? cost(r.cost) : undefined],
    ["Progress", r.progress != null ? r.progress + "%" : undefined],
    ["Capacity used", r.quantity != null ? r.used + " / " + r.quantity : undefined],
    ["Responsibility", r.owner],
    ["Prior value", r.previous],
    ["Current note", r.note],
    ["Evidence", r.proof],
    ["Proposal by", r.proposedBy],
    ["Approval by", r.approvedBy],
    ["Completed by", r.completedBy],
    ["Expiry", r.dueTime],
  ];
  return (
    <>
      <Review r={r} links={links} />
      <dl className="au-facts">
        {entries
          .filter(([, value]) => value != null)
          .map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
      </dl>
      {r.kind === "verification" && (
        <section>
          <h2>Evidence review</h2>
          <p>
            Real originals remain withheld. Face and number plate masking require a trusted service.
          </p>
          <h3>Human verification</h3>
          <p>
            {r.category === "RW01"
              ? "Pothole candidate · preview v1 · simulated low confidence. Suggest RW01. Severity unknown until assessment. Check surface detail manually."
              : "No applicable model. Review location, evidence quality and immediate danger manually."}
          </p>
          {r.category === "RW01" && (
            <details>
              <summary>Model suggestion and quality</summary>
              <p>
                Simulation · possible road surface defect · low confidence. No severity
                recommendation. Ask for a clearer view only when safe. Urgent review can proceed
                without inference.
              </p>
            </details>
          )}
          <h3>Potential matches</h3>
          <ShortList
            rows={rows.filter(
              (v) => v.kind === "incidents" && v.category === r.category && v.road === r.road,
            )}
          />
          <small>
            Compare physical defects before association. No automatic merge or trust exemption.
          </small>
        </section>
      )}
      {r.kind === "users" && r.permissions && (
        <details className="au-disclosure">
          <summary>Scoped permission review</summary>
          <p>
            {r.state === "Suspended"
              ? "Access suspended"
              : "Coastal register · assigned jurisdiction"}
          </p>
          <ul>
            {r.permissions.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>
        </details>
      )}
      {r.kind === "assets" && (
        <p>
          {links.filter((v) => v.kind === "incidents").length} related issues ·{" "}
          {links.filter((v) => v.kind === "inspections").length} inspections ·{" "}
          {links.filter((v) => v.kind === "maintenance" && !v.closed).length} outstanding repairs.
          Recurrence requires field assessment.
        </p>
      )}
      {r.kind === "policies" && (
        <p>
          Version {r.revision} ·{" "}
          {r.submitted != null
            ? r.submitted + " active incidents in the simulation cohort."
            : "No simulation recorded."}{" "}
          Live activation and rollback require trusted execution.
        </p>
      )}
      {r.kind === "communications" && (
        <p>Preview audience · {r.group}. No messages dispatched or delivery receipts available.</p>
      )}
      {r.kind === "governance" && (
        <p>
          Review records cannot grant access, erase data or release publications. The service must
          confirm legal basis, expiry and enforcement.
        </p>
      )}
      {r.kind === "platform" && (
        <p>
          Development status only. No production telemetry, credentials or external connections.
        </p>
      )}
      {["incidents", "assets", "maintenance", "inspections"].includes(r.kind) && (
        <section>
          <h2>Related records</h2>
          <ShortList rows={links} />
        </section>
      )}
    </>
  );
}
function Agenda({ rows }: { rows: Item[] }) {
  const sorted = rows.toSorted((a, b) => (a.due ?? "9999").localeCompare(b.due ?? "9999"));
  return (
    <section>
      <h2>Team calendar</h2>
      <small>One synthetic booking per crew per day. Check dependencies before rescheduling.</small>
      {Array.from(new Set(sorted.map((r) => r.due))).map((d) => (
        <div className="au-day" key={d ?? "missing"}>
          <b>{d ?? "Unscheduled"}</b>
          <div>
            {sorted
              .filter((r) => r.due === d)
              .map((r) => (
                <Link href={pathFor("maintenance", r.id)} key={r.id}>
                  <span>{r.title}</span> · {r.assigned.join(", ") || "Unassigned"} ·{" "}
                  {overdue(r) ? "Overdue" : r.state}
                </Link>
              ))}
          </div>
        </div>
      ))}
    </section>
  );
}
export default function Register({ module: k, session, data, id, perform }: Props) {
  const params = useSearchParams();
  const [filterOpen, expand] = useState(false);
  const [audit, filterAudit] = useState("");
  if (k === "maps") return <MapView rows={data.rows} />;
  if (k === "audit")
    return (
      <>
        <h1>Audit history</h1>
        <label>
          Search decisions
          <InputSearch value={audit} set={filterAudit} />
        </label>
        {allowed(session, "audit.export", undefined, false, "report") && (
          <AuditExport session={session} query={audit} />
        )}
        <Trail
          events={data.history.filter((e) =>
            [e.actor, e.action, e.record, e.scope]
              .join(" ")
              .toLowerCase()
              .includes(audit.toLowerCase()),
          )}
        />
      </>
    );
  const kind = k === "schedule" ? "maintenance" : k;
  const all = data.rows.filter((r) => r.kind === kind);
  if (kind === "verification")
    all.sort(
      (a, b) =>
        Number(b.priority === "Urgent") - Number(a.priority === "Urgent") ||
        Number(b.state === "Under verification") - Number(a.state === "Under verification") ||
        b.day.localeCompare(a.day),
    );
  const blank = root(kind);
  const canCreate = operations(session, blank).length > 0;
  const item = id === "new" && canCreate ? blank : all.find((r) => r.id === id);
  const denied = (
    <>
      <h1>Record unavailable</h1>
      <p>Check your organisation, assignment and current access.</p>
    </>
  );
  if (id && !(k === "resources" && ["teams", "contractors"].includes(id))) {
    if (!item) return denied;
    return (
      <>
        <div className="au-title">
          <div>
            <h1>{item.title}</h1>
            {id !== "new" && operations(session, item).length > 0 && (
              <a className="au-jump rw-link" href="#decision">
                Go to decision
              </a>
            )}
            <small>
              {modules[k][0]} · {item.state} · Simulation
            </small>
          </div>
        </div>
        <div className={id === "new" ? "au-create" : "au-split au-detail"}>
          <div>
            {id !== "new" && (
              <>
                <Facts item={item} rows={data.rows} />
                <Trail events={data.history.filter((e) => e.record === id)} />
              </>
            )}
          </div>
          <Decision
            key={item.id + ":" + item.version}
            session={session}
            rows={data.rows}
            item={item}
            perform={perform}
          />
        </div>
      </>
    );
  }
  const filters = [
    [
      "state",
      "Status",
      [...(k === "incidents" ? ["Active"] : []), ...new Set(all.map((r) => r.state))],
    ],
    ["group", "Group", Array.from(new Set(all.map((r) => r.group)))],
    ["category", "Category", Array.from(new Set(all.map((r) => r.category ?? "").filter(Boolean)))],
    [
      "severity",
      "Severity",
      Array.from(new Set(all.map((r) => r.assessed ?? r.place?.severity ?? "").filter(Boolean))),
    ],
    [
      "responsibility",
      "Responsibility",
      all.some((r) => r.assigned.length || r.due) ? ["My assignments", "Overdue"] : [],
    ],
  ] as const;
  function filter(name: string, value: string) {
    const q = new URLSearchParams();
    for (const [key, , opts] of filters) {
      const val = key === name ? value : params.get(key);
      if (val && opts.some((s) => s === val)) q.set(key, val);
    }
    window.history.replaceState(null, "", location.pathname + (q.size ? "?" + q : ""));
  }
  const rows = all.filter(
    (r) =>
      (!id || r.group === (id === "teams" ? "Team" : "Contractor")) &&
      filters.every(([name, , opts]) => {
        const v = params.get(name);
        if (!v || !opts.some((x) => x === v)) return true;
        if (name === "responsibility")
          return v === "Overdue" ? overdue(r) : r.assigned.includes(session.identity.id);
        if (k === "incidents" && name === "state" && v === "Active") return active(r);
        return (name === "severity" ? (r.assessed ?? r.place?.severity) : r[name]) === v;
      }),
  );
  return (
    <>
      <div className="au-title">
        <div>
          <h1>{modules[k][0]}</h1>
          <small>Coastal office · Simulation · 18 Dec 2026</small>
        </div>
        {canCreate && (
          <Link
            className="rw-btn"
            data-size="regular"
            data-variant="primary"
            href={pathFor(kind, "new")}
          >
            {operations(session, blank)[0].label}
          </Link>
        )}
      </div>
      {allowed(session, "analytics.view") && <Context rows={rows} k={k} session={session} />}
      {k === "governance" && allowed(session, "oversight.view") && (
        <section>
          <h2>Office oversight</h2>
          <small>Assigned coverage only · no national extrapolation</small>
          <Bars
            entries={distribution(
              data.rows.filter((r) => r.kind === "incidents"),
              (r) => r.group,
            )}
            total={data.rows.filter((r) => r.kind === "incidents").length}
          />
        </section>
      )}
      <Portfolio k={k} rows={rows} all={data.rows} />
      <button
        type="button"
        className="au-filter-toggle"
        aria-expanded={filterOpen}
        onClick={() => expand(!filterOpen)}
      >
        Filters · {rows.length} records {filterOpen ? "−" : "+"}
      </button>
      <div className="au-controls" data-expanded={filterOpen}>
        {filters.map(([name, label, opts]) =>
          opts.length ? (
            <label key={name}>
              {label}
              <Select value={params.get(name) ?? ""} onChange={(e) => filter(name, e.target.value)}>
                <option value="">All</option>
                {Array.from(new Set<string>(opts)).map((o) => (
                  <option key={o}>{o}</option>
                ))}
              </Select>
            </label>
          ) : null,
        )}
        <Button
          variant="quiet"
          onClick={() => window.history.replaceState(null, "", location.pathname)}
        >
          Reset filters
        </Button>
      </div>
      {k === "schedule" && <Agenda rows={rows} />}
      <Records
        label={modules[k][0]}
        rows={rows}
        columns={[
          {
            id: "title",
            label: "Record",
            value: (r) => r.title + " " + r.id,
            cell: (r) => (
              <Link className="au-name" href={pathFor(kind, r.id)}>
                {r.category && <CategoryIcon id={r.category} />}
                <span>
                  {r.title}
                  <small>{r.id}</small>
                </span>
              </Link>
            ),
          },
          { id: "context", label: "Context", value: (r) => r.road ?? r.group },
          { id: "state", label: "Status", value: (r) => r.state },
          ...(k === "incidents"
            ? [
                {
                  id: "severity",
                  label: "Severity",
                  value: (r: Item) => r.assessed ?? r.place?.severity ?? "Unknown",
                  cell: (r: Item) => (
                    <strong
                      style={{
                        color: "var(--" + (r.place?.severity ?? "muted").toLowerCase() + ")",
                      }}
                    >
                      {r.place?.severity ?? "Unknown"}
                    </strong>
                  ),
                },
              ]
            : []),
          {
            id: "due",
            label: "Due / recorded",
            value: (r) => r.due ?? r.day,
            cell: (r) => (
              <span>
                {r.due ?? r.day}
                {overdue(r) && <small>Overdue</small>}
              </span>
            ),
          },
        ]}
      />
    </>
  );
}
function InputSearch({ value, set }: { value: string; set: (v: string) => void }) {
  return (
    <input type="search" className="rw-input" value={value} onChange={(e) => set(e.target.value)} />
  );
}
