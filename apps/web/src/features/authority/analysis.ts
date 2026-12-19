import { visible, allowed, severity, active, today, type Item, type Kind } from "./domain";
import {
  days,
  median,
  canonical,
  overdue,
  distribution,
  intervals,
  percent,
  p90,
  repairCost,
} from "./metrics";
import { type Criteria, shift, inPeriod, matches, level, district } from "./filters";
import type { MetricId } from "./definitions";
import type { MockSession } from "@/features/authentication/models";
import type { Snapshot } from "./service";
import type { participation } from "./participation";

export const domains = {
  executive: "Executive overview",
  incidents: "Incident intelligence",
  geography: "Geographic intelligence",
  maintenance: "Maintenance performance",
  assets: "Asset intelligence",
  inspections: "Inspection coverage",
  resources: "Resources and expenditure",
  participation: "Citizen participation",
  moderation: "Moderation and verification",
  comparison: "Authority comparisons",
  oversight: "Oversight and accountability",
  technical: "Technical operations",
  quality: "Platform and data quality",
  forecast: "Predictive scenarios",
  decisions: "Decision support",
};
export type Domain = keyof typeof domains;
export function available(s: MockSession) {
  if (!allowed(s, "analytics.view")) return [];
  return (Object.keys(domains) as Domain[]).filter((k) => {
    switch (k) {
      case "maintenance":
        return allowed(s, "work_orders.view");
      case "assets":
        return allowed(s, "assets.view");
      case "inspections":
        return allowed(s, "inspections.schedule") || s.identity.id === "surveyor";
      case "resources":
        return allowed(s, "resources.view");
      case "moderation":
        return visible(s, "verification");
      case "geography":
        return allowed(s, "geospatial.view") && allowed(s, "incidents.view");
      case "forecast":
      case "decisions":
        return allowed(s, "analytics.scenario");
      case "comparison":
        return allowed(s, "oversight.view") && allowed(s, "incidents.view");
      case "technical":
        return allowed(s, "platform_monitoring.view");
      case "oversight":
        return allowed(s, "oversight.view");
      case "quality":
        return true;
      default:
        return allowed(s, "incidents.view");
    }
  });
}
export type Measure = {
  id: MetricId | null;
  label: string;
  value: number | null;
  unit: string;
  basis: string;
  stock: boolean;
};
export const format = (m: Measure) =>
  m.value === null
    ? "—"
    : new Intl.NumberFormat("en-GH", { maximumFractionDigits: 2 }).format(m.value) +
      (m.unit === "%" ? "%" : m.unit === "days" ? " d" : "");
export type Breakdown = { title: string; entries: [string, number][] };
export function analyse(
  data: Snapshot,
  c: Criteria,
  k: Domain,
  people: ReturnType<typeof participation> | null,
) {
  const rows = data.rows.filter((r) => canonical(r) && matches(r, c, data.rows));
  const of = (kind: Kind) => rows.filter((r) => r.kind === kind);
  const period = (r: Item) => inPeriod(c, r.day),
    stock = c.to === today;
  const incidents = of("incidents"),
    created = incidents.filter(period),
    open = incidents.filter(active),
    critical = open.filter((r) => level(r) === "Critical"),
    age = intervals(open, () => today),
    acknowledged = incidents.filter((r) => inPeriod(c, r.ack)),
    resolved = incidents.filter((r) => inPeriod(c, r.resolved)),
    ack = intervals(acknowledged, (r) => r.ack),
    duration = intervals(resolved, (r) => r.resolved),
    jobs = of("maintenance"),
    working = jobs.filter((r) => !["Verified", "Cancelled"].includes(r.state)),
    approved = jobs.filter(
      (r) =>
        r.state === "Verified" &&
        r.approvedBy &&
        r.approvedBy !== r.completedBy &&
        inPeriod(c, r.closed),
    ),
    dated = approved.filter((r) => r.originalDue && r.actualFinish),
    onTime = dated.filter((r) => r.actualFinish! <= r.originalDue!),
    inspections = of("inspections"),
    due = inspections.filter((r) => inPeriod(c, r.originalDue ?? r.due) && r.state !== "Cancelled"),
    targets = (rs: Item[]) =>
      new Set(rs.map((r) => r.links.find((x) => x.startsWith("AST-")) ?? r.links[0] ?? r.id)).size,
    visited = due.filter(
      (r) => r.state === "Completed" && r.finding && r.closed && r.closed <= c.to,
    ),
    assets = of("assets"),
    resources = of("resources"),
    reviews = of("verification"),
    decisions = reviews.filter(
      (r) =>
        inPeriod(c, r.decided) &&
        ["Approved", "Verified", "Rejected", "Associated"].includes(r.state),
    ),
    pending = reviews.filter(
      (r) => !["Approved", "Associated", "Rejected", "Verified"].includes(r.state),
    ),
    reviewTime = intervals(decisions, (r) => r.decided),
    reviewed = reviews.filter((r) => r.evidenceStatus),
    exceptions = reviewed.filter((r) => r.evidenceStatus !== "Masking reviewed"),
    costs = jobs.filter((r) => inPeriod(c, r.spentOn) && r.cost !== undefined),
    repeats = assets.filter((a) => incidents.filter((i) => i.links.includes(a.id)).length > 1),
    workload = working.filter((r) => r.assigned.length);
  const measures: Measure[] = [],
    charts: Breakdown[] = [];
  const add = (
    id: MetricId | null,
    label: string,
    value: number | null,
    basis: string,
    unit = "count",
    snapshot = false,
  ) =>
    measures.push({
      id,
      label,
      value: snapshot && !stock ? null : value,
      basis: snapshot && !stock ? "Historical snapshot unavailable" : basis,
      unit,
      stock: snapshot,
    });
  const current = (id: MetricId | null, label: string, value: number, basis = "At cutoff") =>
    add(id, label, value, basis, "count", true);
  const split = (title: string, rs: Item[], field: (r: Item) => string) =>
    charts.push({ title, entries: distribution(rs, field) });
  const time = (
    id: MetricId | null,
    label: string,
    series: number[],
    all: number,
    snapshot = false,
  ) =>
    add(
      id,
      label,
      median(series),
      series.length + " of " + all + " dated · p90 " + (p90(series) ?? "—") + " d",
      "days",
      snapshot,
    );
  const count = (action: string) =>
    data.history.filter(
      (e) =>
        e.action === action &&
        inPeriod(c, e.at.slice(0, 10) > today ? today : e.at.slice(0, 10)) &&
        rows.some((r) => r.id === e.record),
    ).length;
  const rate = (id: MetricId, label: string, n: number, d: number) =>
    add(id, label, percent(n, d), n + " of " + d + " eligible", "%");
  const byState = (r: Item) => r.state,
    category = (r: Item) => r.category ?? "Unknown";
  let detail = created;
  switch (k) {
    case "executive":
    case "incidents":
    case "geography":
    case "comparison":
    case "decisions":
    case "forecast": {
      add("MET01", "Accepted reports", people?.total ?? null, "Submissions");
      add("MET02", "New incidents", created.length, "Distinct issues");
      current("MET04", "Active incidents", open.length, "Open at cutoff");
      time("MET05", "Median backlog age", age, open.length, true);
      time("MET07", "Acknowledgement", ack, acknowledged.length);
      time("MET08", "Resolution", duration, resolved.length);
      add(
        "MET02",
        "Verified incidents",
        created.filter((r) => r.verified).length,
        "Created in period",
      );
      current("MET06", "Critical incidents", critical.length, "Active at cutoff");
      current(null, "Awaiting acknowledgement", open.filter((r) => !r.ack).length);
      current(null, "Outstanding assignments", open.filter((r) => r.assigned.length).length);
      if (people) rate("MET09", "Verification rate", people.verified, people.decided);
      split(stock ? "Active by severity" : "New by severity", stock ? open : created, level);
      split("New by category", created, category);
      split("New by district", created, district);
      if (stock) {
        split("Open by stage", open, byState);
        split("Operational priority", open, (r) => r.priority ?? "Unassigned");
        split("Age of outstanding cases", open, (r) =>
          days(r.day) < 7 ? "Under 7 d" : days(r.day) < 14 ? "7–13 d" : "14+ d",
        );
        split(
          "Awaiting assessment",
          open.filter((r) => ["Acknowledged", "Assessment scheduled"].includes(r.state)),
          district,
        );
        split(
          "Waiting for acknowledgement",
          open.filter((r) => !r.ack),
          district,
        );
      }
      if (k === "incidents") {
        detail = stock ? open : created;
        measures.unshift(...measures.splice(4, 2));
        const bins = (times: number[]) =>
          ["Same day", "1–3 days", "4+ days"].map((label, i): [string, number] => [
            label,
            times.filter((t) => (i === 0 ? t === 0 : i === 1 ? t > 0 && t <= 3 : t > 3)).length,
          ]);
        charts.unshift(
          { title: "Acknowledgement time", entries: bins(ack) },
          { title: "Resolution time", entries: bins(duration) },
        );
      }
      if (k === "decisions" || k === "forecast") detail = stock ? open : created;
      break;
    }
    case "maintenance": {
      detail = jobs.filter(
        (r) => period(r) || inPeriod(c, r.closed) || (stock && working.includes(r)),
      );
      add(null, "New orders", jobs.filter(period).length, "Issued in period");
      add("MET10", "Approved repairs", approved.length, "Independent review");
      rate("MET11", "On time", onTime.length, dated.length);
      current(null, "Overdue", working.filter(overdue).length, "Open past due");
      time(
        null,
        "Work duration",
        intervals(
          approved,
          (r) => r.actualFinish,
          (r) => r.started,
        ),
        approved.length,
      );
      const delay = jobs
        .flatMap((r) => [
          ...(r.delays ?? []),
          ...(r.delayStart ? [{ from: r.delayStart, to: today }] : []),
        ])
        .map((d) =>
          days(d.from < c.from ? c.from : d.from, d.to > shift(c.to, 1) ? shift(c.to, 1) : d.to),
        )
        .filter((n) => n >= 0);
      add(
        "MET12",
        "Recorded delays",
        delay.length ? delay.reduce((a, b) => a + b, 0) : null,
        delay.length + " timed episodes",
        "days",
      );
      add("MET25", "Returns for rework", count("Return for rework"), "Local events");
      current(
        null,
        "Awaiting verification",
        jobs.filter((r) => r.state === "Awaiting verification").length,
      );
      current("MET20", "Assigned work", workload.length);
      split("Approved work by purpose", approved, (r) => r.group);
      split("Order status", detail, byState);
      split("Order mix", detail, (r) => r.group);
      if (stock) split("Current workload", working, (r) => r.assigned.join(", ") || "Unassigned");
      split("Repeated work by road", approved, (r) => r.road ?? r.place?.road ?? "Unlocated");
      break;
    }
    case "assets":
      detail = stock ? assets : assets.filter(period);
      current(null, "Assets", assets.length);
      current(null, "Repeat issues", repeats.length, "Assets with multiple issues");
      add(
        "MET10",
        "Approved repairs",
        approved.filter((j) => assets.some((a) => j.links.includes(a.id))).length,
        "Linked to assets",
      );
      current(null, "Unknown condition", assets.filter((r) => !r.place?.condition).length);
      add("MET16", "Validated condition", null, "No certified assessments");
      add("MET19", "Deterioration", null, "Comparable scale pending");
      add("MET14", "Verified recurrence", null, "Eligibility window pending");
      split("Reported condition", detail, (r) => r.place?.condition ?? r.state);
      split("Asset classes", detail, (r) => r.group);
      split(
        "Related incidents",
        detail,
        (r) => incidents.filter((i) => i.links.includes(r.id)).length + " issues",
      );
      break;
    case "inspections":
      detail = due;
      rate("MET17", "Coverage", targets(visited), targets(due));
      add(null, "Planned targets", targets(due), "Distinct targets due");
      add("MET18", "Accepted findings", visited.length, "Completed visits");
      current(null, "Open findings", inspections.filter((r) => r.state === "Finding open").length);
      split("Visits due", due, byState);
      split("Findings", visited, (r) => r.finding!);
      split("Inspection purpose", due, (r) => r.group);
      break;
    case "resources": {
      detail = stock ? resources : [];
      current(
        null,
        "Available",
        resources.filter((r) => r.state === "Available").length,
        "Resource records",
      );
      current(null, "Fully allocated", resources.filter((r) => r.used === r.quantity).length);
      add(
        "MET23",
        "Recorded spend",
        costs.length ? costs.reduce((sum, r) => sum + r.cost!, 0) : null,
        costs.length + " dated orders · GHS",
        "GHS",
      );
      add(
        "MET24",
        "Cost per repair",
        repairCost(approved),
        approved.filter((r) => r.cost != null).length + " of " + approved.length + " costs · GHS",
        "GHS",
      );
      add("MET21", "Resource utilization", null, "Comparable resource-hours unavailable", "%");
      if (stock)
        for (const r of resources.filter((r) => r.group === "Material")) {
          current("MET22", r.title + " allocated", r.used ?? 0, "Reserved now");
          current("MET22", r.title + " consumed", r.consumed ?? 0, "Recorded to date");
        }
      const matched = costs.filter((r) => r.amount != null);
      add(
        "MET23",
        "Matched estimate",
        matched.length ? matched.reduce((n, r) => n + r.amount!, 0) : null,
        matched.length + " matched orders · GHS",
        "GHS",
      );
      add(
        "MET23",
        "Actual less estimate",
        matched.length ? matched.reduce((n, r) => n + r.cost! - r.amount!, 0) : null,
        matched.length + " matched orders · GHS",
        "GHS",
      );
      split("Availability", detail, byState);
      split("Resource class", detail, (r) => r.group);
      split(
        "Resource holds",
        stock ? working.filter((r) => r.state === "Awaiting resources") : [],
        (r) => r.group,
      );
      break;
    }
    case "participation":
      detail = created;
      add("MET01", "Reports", people?.total ?? null, "Accepted submissions");
      add("MET37", "Contributors", people?.contributors ?? null, "Distinct sources");
      add("MET03", "Confirmations", people?.confirmations ?? null, "Once per source and issue");
      add(null, "Associated reports", people?.linked ?? null, "Linked to an incident");
      add(null, "Repair feedback", people?.feedback ?? null, "Includes reassessment requests");
      add("MET13", "Reopening rate", null, "Observation policy pending", "%");
      charts.push({ title: "Reporting by category", entries: people?.byCategory ?? [] });
      split("Incidents by category", created, category);
      break;
    case "moderation":
      detail = reviews.filter(
        (r) => period(r) || decisions.includes(r) || (stock && pending.includes(r)),
      );
      current("MET26", "Awaiting decision", pending.length);
      rate(
        "MET09",
        "Verification rate",
        decisions.filter((r) => r.state !== "Rejected").length,
        decisions.length,
      );
      time("MET26", "Review duration", reviewTime, decisions.length);
      current(
        "MET29",
        "Privacy exceptions",
        exceptions.length,
        reviewed.length + " recorded reviews",
      );
      add("MET27", "Reclassifications", count("Reclassify"), "Local events");
      add("MET28", "Associations", count("Associate same issue"), "Local events");
      add("MET28", "Merges", count("Merge same defect"), "Local events");
      add("MET28", "Reversals", count("Reverse merge"), "Local events");
      add("MET30", "Appeals upheld", count("Uphold decision"), "Local events");
      add("MET30", "Appeals returned", count("Return for review"), "Local events");
      add(null, "AI disagreements", count("Record AI disagreement"), "Preview only");
      for (const id of ["MET31", "MET32", "MET33", "MET34"] as const)
        add(
          id,
          { MET31: "Precision", MET32: "Recall", MET33: "F1", MET34: "Correction rate" }[id],
          null,
          "No validated prediction set",
        );
      split("Human decisions", decisions, byState);
      split("Review queue", detail, byState);
      split("Evidence quality", detail, (r) =>
        r.quality?.startsWith("Disputed") ? "Disputed" : r.quality ? "Assessed" : "No review",
      );
      split("Evidence handling", detail, (r) => r.evidenceStatus ?? "No recorded review");
      if (stock) split("Pending review age", pending, (r) => days(r.day) + " d");
      break;
    case "technical":
      detail = of("platform").filter(period);
      add(null, "Service records", detail.length, "Observed in simulation");
      add(null, "Recovery requests", count("Request recovery review"), "Recorded events");
      add("MET36", "Latency p95", null, "Monitoring unavailable");
      add("MET36", "Error rate", null, "No request denominator", "%");
      split("Service status", detail, byState);
      split("Technical coverage", detail, (r) => r.group);
      break;
    case "oversight":
      detail = of("governance").filter(period);
      add(null, "Review records", detail.length, "Opened in period");
      add(
        null,
        "Pending review",
        detail.filter((r) => r.state === "Pending review").length,
        "Of period cohort",
      );
      add(
        null,
        "Responsibility reviews",
        detail.filter((r) => r.group === "Responsibility review").length,
        "Opened in period",
      );
      add("MET35", "Compliance rate", null, "No approved policy denominator", "%");
      split("Review status", detail, byState);
      split("Review area", detail, (r) => r.group);
      break;
    case "quality":
      detail = rows.filter(
        (r) =>
          ["incidents", "platform", "governance", "communications"].includes(r.kind) && period(r),
      );
      rate("MET36", "Located issues", created.filter((r) => r.place).length, created.length);
      add(
        null,
        "Missing locations",
        created.length ? created.filter((r) => !r.place).length : null,
        "New incidents",
      );
      add("MET35", "Policy exceptions", null, "No agreed evaluation rules");
      add("MET36", "Service latency", null, "Telemetry unavailable");
      split("Record coverage", detail, (r) => r.kind);
      split("Review status", detail, byState);
      break;
  }
  for (const chart of charts.filter((v) => v.title.endsWith("by severity"))) {
    const rank = (v: string) => severity.findIndex((l) => l === v);
    chart.entries.sort((a, b) => rank(b[0]) - rank(a[0]));
  }
  const daily = Array.from({ length: days(c.from, c.to) + 1 }, (_, i) => {
    const day = shift(c.from, i);
    return {
      day,
      reports: people ? (people.daily[day] ?? 0) : null,
      issues: created.filter((r) => r.day === day).length,
    };
  });
  return { measures, charts, detail, daily, created, open, working, repeats, rows };
}
export type Analysis = ReturnType<typeof analyse>;
