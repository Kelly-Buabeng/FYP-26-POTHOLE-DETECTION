import type { MockSession } from "@/features/authentication/models";
import { allowed, readable, type Kind, type Item } from "./domain";
import { analyse, available, type Analysis, type Domain } from "./analysis";
import { authorityService } from "./service";
import { type Criteria, scopeLabel, validWindow, previous } from "./filters";

export const fields = ["Reference", "Date", "Category", "Status"] as const;
export type Column = (typeof fields)[number];
export const columns = (row: Item) => ({
  Reference: row.id,
  Date: row.day,
  Category: row.category ?? "Unknown",
  Status: row.state,
});
export const authorized = (s: MockSession, k?: Domain) =>
  allowed(s, "analytics.view") &&
  allowed(
    s,
    k === "technical"
      ? "platform_reports.export"
      : k === "oversight"
        ? "governance_reports.export"
        : "analytics.export",
    undefined,
    false,
    "report",
  );
const exportGrants: Partial<
  Record<Kind, import("@/features/authentication/permission-catalogue").PermissionId>
> = {
  incidents: "incidents.export",
  assets: "assets.export",
  maintenance: "maintenance.export",
  resources: "resources.export",
  governance: "governance_reports.export",
};
export function recordExport(s: MockSession, rows: Item[]) {
  return (
    authorized(s) &&
    allowed(s, "analytics.drilldown") &&
    rows.length > 0 &&
    rows.every((r) => {
      const p = exportGrants[r.kind];
      return !!p && readable(s, r) && allowed(s, p, r, false, "report");
    })
  );
}
export function csvCell(value: string | number) {
  const raw = String(value),
    safe =
      typeof value === "string" &&
      (/^[\s\u0000-\u001f\uFEFF]*[=+@\-]/u.test(raw) || /^[\r\n\t]/.test(raw))
        ? "'" + raw
        : raw;
  return '"' + safe.replaceAll('"', '""') + '"';
}
export type Definition = {
  domain: Domain;
  c: Criteria;
  metrics: string[];
  fields: Column[];
  detail: boolean;
};
export function reportRows(
  data: Analysis,
  d: Definition,
  generated: string,
  stamp: string,
  prior?: Analysis,
) {
  const selected = data.measures.filter((m) => d.metrics.includes(m.label));
  const chosen = Array.from(new Set(d.fields.filter((f) => fields.includes(f))));
  const context = [
    "Coastal portfolio",
    scopeLabel(d.c),
    generated,
    "Synthetic register v1 · " + stamp,
  ];
  const headers = ["Portfolio", "Selection", "Generated UTC", "Source"];
  if (d.detail)
    return [
      ["Record", ...chosen, ...headers],
      ...data.detail.map((r) => [r.kind, ...chosen.map((f) => columns(r)[f]), ...context]),
    ];
  return [
    [
      "Metric",
      "Measure",
      "Selected",
      "Unit",
      "Eligibility",
      "Previous",
      "Previous period",
      ...headers,
    ],
    ...selected.map((m) => {
      const old = prior?.measures.find((x) => x.label === m.label);
      return [
        m.id ?? "Context",
        m.label,
        m.value ?? "Unavailable",
        m.unit,
        m.basis,
        old?.value ?? "Unavailable",
        prior ? scopeLabel(previous(d.c)) : "Off",
        ...context,
      ];
    }),
  ];
}
export function generate(
  s: MockSession,
  d: Definition,
  generated: string,
  stamp: string,
  mode: "csv" | "print",
) {
  if (
    !authorized(s, d.domain) ||
    !validWindow(d.c) ||
    !available(s).includes(d.domain) ||
    !d.metrics.length
  )
    throw Error("Report retrieval denied.");
  const fresh = authorityService.read(s);
  if (fresh.stamp !== stamp) throw Error("Source changed. Refresh before generating.");
  const calculate = (c: Criteria) =>
    analyse(fresh, c, d.domain, authorityService.participation(s, c));
  const data = calculate(d.c);
  if (
    !data.rows.length ||
    !d.metrics.every((label) => data.measures.some((m) => m.label === label)) ||
    (d.detail &&
      (!d.fields.length ||
        d.fields.some((f) => !fields.includes(f)) ||
        !recordExport(s, data.detail)))
  )
    throw Error("Review export scope and field access.");
  const rows = reportRows(
    data,
    d,
    generated,
    stamp,
    d.c.compare ? calculate(previous(d.c)) : undefined,
  );
  if (rows.length === 1) throw Error("No eligible rows.");
  return {
    count: rows.length - 1,
    mode,
    body: rows.map((r) => r.map(csvCell).join(",")).join("\r\n"),
  };
}
