import type { Item } from "./domain";
import { today } from "./domain";
import { days } from "./metrics";

export const dimensions = {
  region: "Region",
  district: "District",
  office: "Organisation",
  zone: "Jurisdiction",
  category: "Infrastructure category",
  severity: "Severity",
  priority: "Priority",
  status: "Lifecycle status",
  asset: "Asset category",
  work: "Maintenance type",
  team: "Responsible team",
};
export type Dimension = keyof typeof dimensions;
export const keys = Object.keys(dimensions) as Dimension[];
export type Criteria = Partial<Record<Dimension, string>> & {
  from: string;
  to: string;
  compare: boolean;
};
export const defaults: Criteria = { from: "2026-12-05", to: today, compare: true };
export function shift(date: string, offset: number) {
  return new Date(Date.parse(date) + offset * 86400000).toISOString().slice(0, 10);
}
export function previous(c: Criteria): Criteria {
  const span = days(c.from, c.to) + 1;
  return { ...c, from: shift(c.from, -span), to: shift(c.to, -span), compare: false };
}
export const inPeriod = (c: Criteria, date?: string) => !!date && date >= c.from && date <= c.to;
export function validWindow(c: Criteria) {
  const valid = (x: string) =>
    /^20\d\d-\d\d-\d\d$/.test(x) && Number.isFinite(Date.parse(x)) && shift(x, 0) === x;
  return (
    valid(c.from) && valid(c.to) && c.from <= c.to && c.to <= today && days(c.from, c.to) < 366
  );
}
export const district = (r: Item) => r.place?.area ?? "Unlocated";
export const level = (r: Item) => r.assessed ?? r.place?.severity ?? "Unassessed";
export function attributes(r: Item) {
  return {
    region: r.place ? "Coastal study region" : "Unlocated",
    district: district(r),
    office: r.desk ?? "Coastal office",
    zone: r.zone,
    category: r.category ?? "Unclassified",
    severity: r.kind === "incidents" ? level(r) : "",
    priority: r.priority ?? "Unassigned",
    status: r.state,
    asset: r.kind === "assets" ? r.group : "",
    work: r.kind === "maintenance" ? r.group : "",
    team: r.assigned.join(", "),
  };
}
export function matches(r: Item, c: Criteria, linked: Item[] = []) {
  const a = attributes(r);
  return keys.every(
    (k) =>
      !c[k] ||
      c[k] === a[k] ||
      (["asset", "work", "team"].includes(k) &&
        linked.some((l) => r.links.includes(l.id) && attributes(l)[k] === c[k])),
  );
}
export function scopeLabel(c: Criteria) {
  return [
    c.from + " – " + c.to + " GMT",
    ...keys.filter((k) => c[k]).map((k) => dimensions[k] + " · " + c[k]),
  ].join(" / ");
}
export function parseFilters(q: URLSearchParams, rows: Item[]) {
  const c = {
    ...defaults,
    from: q.get("from") ?? defaults.from,
    to: q.get("to") ?? defaults.to,
    compare: q.get("compare") !== "off",
  };
  for (const k of keys) {
    const v = q.get(k);
    if (v)
      Object.assign(c, { [k]: rows.some((r) => attributes(r)[k] === v) ? v : "Unavailable scope" });
  }
  return c;
}
export function serialize(c: Criteria) {
  const q = new URLSearchParams({ from: c.from, to: c.to, compare: c.compare ? "on" : "off" });
  for (const k of keys) if (c[k]) q.set(k, c[k]!);
  return q.toString();
}
