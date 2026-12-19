import { useState } from "react";
import { Select } from "@/components/ui/controls";
import { type Item, type Module, active } from "./domain";
import { overdue, distribution, median, days } from "./metrics";
import { Bars, ShortList } from "./overview";

function Ratio({ name, count, base }: { name: string; count: number; base: number }) {
  return (
    <div className="au-row">
      <span>{name}</span>
      <b>{base ? count + " / " + base : "Unavailable"}</b>
    </div>
  );
}
export function Portfolio({ k, rows, all }: { k: Module; rows: Item[]; all: Item[] }) {
  const [slice, setSlice] = useState("All records");
  const issues = all.filter((r) => r.kind === "incidents" && active(r));
  const jobs = all.filter((r) => r.kind === "maintenance");
  const inspections = all.filter((r) => r.kind === "inspections");
  const assets = all.filter((r) => r.kind === "assets");
  const linked = (r: Item, target: Item[]) => target.filter((v) => r.links.includes(v.id));
  switch (k) {
    case "assets":
    case "inspections": {
      const checked = assets.filter((r) =>
        linked(r, inspections).some((v) => v.state === "Completed"),
      );
      const findings = inspections.filter((i) => i.state === "Finding open");
      return (
        <details className="au-disclosure">
          <summary>Office inspection coverage and repeat issues</summary>
          <Ratio
            name="Assets with a completed inspection"
            count={checked.length}
            base={assets.length}
          />
          <Ratio
            name="Inspections with outstanding findings"
            count={findings.length}
            base={inspections.length}
          />
          <Ratio
            name="Assets linked to multiple incidents"
            count={assets.filter((a) => linked(a, issues).length > 1).length}
            base={assets.length}
          />
          <p>
            Current office inventory. Repeat links prompt investigation. Deterioration requires
            comparable, dated observations.
          </p>
          <ShortList rows={findings} />
        </details>
      );
    }
    case "resources":
      return (
        <details className="au-disclosure">
          <summary>Availability, allocations and crew workload</summary>
          {rows.map((r) => (
            <Ratio
              key={r.id}
              name={r.title + " · " + r.state}
              count={r.used ?? 0}
              base={r.quantity ?? 0}
            />
          ))}
          <h3>Open orders by assignee</h3>
          <Bars
            entries={distribution(
              jobs.filter((j) => !j.closed && j.state !== "Cancelled"),
              (j) => j.assigned.join(", ") || "Unassigned",
            )}
            total={jobs.length}
          />
          <p>
            Allocated units out of listed capacity. Material balances and personnel counts are
            separate.
          </p>
        </details>
      );
    case "verification": {
      const decisions = rows.filter((r) =>
        ["Approved", "Associated", "Rejected"].includes(r.state),
      );
      return (
        <details className="au-disclosure">
          <summary>Decision quality and priority review</summary>
          <Ratio
            name="Approved or associated decisions"
            count={decisions.filter((v) => v.state !== "Rejected").length}
            base={decisions.length}
          />
          <Ratio
            name="Privacy holds"
            count={rows.filter((r) => r.evidenceStatus === "Privacy hold").length}
            base={rows.length}
          />
          <Ratio
            name="Cases marked urgent"
            count={rows.filter((v) => v.priority === "Urgent").length}
            base={rows.length}
          />
          <small>
            These counts describe review decisions. No model benchmark or detection rate is
            available.
          </small>
          <ShortList rows={rows.filter((r) => r.priority === "Urgent" || r.state === "Appealed")} />
        </details>
      );
    }
    case "governance":
      return issues.length ? (
        <details className="au-disclosure">
          <summary>Unresolved responsibilities and exceptions</summary>
          <label>
            Review queue
            <Select value={slice} onChange={(e) => setSlice(e.target.value)}>
              {["All records", "Pending transfer", "Escalated", "Overdue"].map((v) => (
                <option key={v}>{v}</option>
              ))}
            </Select>
          </label>
          <ShortList
            rows={issues.filter((r) =>
              slice === "Overdue"
                ? overdue(r)
                : slice === "Pending transfer"
                  ? r.transfer
                  : slice === "Escalated"
                    ? r.note?.startsWith("Escalated")
                    : true,
            )}
          />
          <small>
            Assigned territory only. A missed demonstration date is not a service-level violation.
            Publication and export require a separate release decision.
          </small>
        </details>
      ) : null;
    case "platform":
      return (
        <details className="au-disclosure">
          <summary>Service status and technical exceptions</summary>
          <Bars entries={distribution(rows, (r) => r.state)} total={rows.length} />
          <ShortList
            rows={rows.filter((v) => ["Delayed", "Warning", "Investigating"].includes(v.state))}
          />
          <small>
            Counts cover simulated services and technical issues. Production availability, latency
            and model performance are unavailable.
          </small>
        </details>
      );
    case "maintenance":
    case "schedule": {
      const late = rows.filter(
        (r) => r.originalDue && r.actualFinish && r.closed && r.actualFinish > r.originalDue,
      );
      return (
        <details className="au-disclosure">
          <summary>Schedule adherence and maintenance mix</summary>
          <Bars entries={distribution(rows, (r) => r.group)} total={rows.length} />
          <Ratio
            name="Scheduled orders"
            count={rows.filter((r) => r.due).length}
            base={rows.length}
          />
          <p>
            Median delay for {late.length} late completions ·{" "}
            {late.length
              ? median(late.map((v) => days(v.originalDue!, v.actualFinish))) + " days"
              : "unavailable"}
          </p>
          <ShortList rows={rows.filter((r) => overdue(r) || r.state === "Awaiting resources")} />
        </details>
      );
    }
    case "organizations":
      return (
        <details className="au-disclosure">
          <summary>Responsibility exceptions</summary>
          <ShortList rows={rows.filter((v) => v.group === "Jurisdiction")} />
          <small>
            Illustrative office coverage only. A proposal does not change routing or ownership.
          </small>
        </details>
      );
    case "users":
      return (
        <details className="au-disclosure">
          <summary>Membership and access review</summary>
          <Bars entries={distribution(rows, (r) => r.group)} total={rows.length} />
          <ShortList rows={rows.filter((r) => r.state !== "Active")} />
          <p>
            Office membership changes need independent execution. Active development grants are
            displayed on individual records.
          </p>
        </details>
      );
    default:
      return null;
  }
}
