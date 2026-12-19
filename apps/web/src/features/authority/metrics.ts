import { active, today, type Item } from "./domain";
import type { Snapshot } from "./service";
export const days = (start: string, end = today) =>
  Math.floor((Date.parse(end) - Date.parse(start)) / 86400000);
export function median(values: number[]) {
  const series = values.filter(Number.isFinite).sort((a, b) => a - b),
    mid = Math.floor(series.length / 2);
  return !series.length
    ? null
    : series.length % 2
      ? series[mid]
      : (series[mid - 1] + series[mid]) / 2;
}
export const overdue = (r: Item) =>
  Boolean(
    r.due &&
    r.due < today &&
    !r.closed &&
    active(r) &&
    !(r.kind === "maintenance" && r.state === "Verified") &&
    !["Completed", "Cancelled"].includes(r.state),
  );
export function measures(data: Snapshot, incidents: Item[], period: number, filtered: boolean) {
  incidents = incidents.filter(canonical);
  const open = incidents.filter(active);
  const dates = Array.from({ length: period * 2 }, (_, i) =>
    new Date(Date.parse(today) - (period * 2 - i - 1) * 86400000).toISOString().slice(0, 10),
  );
  const daily = dates.map((day) => ({
    day,
    reports: filtered || data.totalReports === null ? null : (data.daily[day] ?? 0),
    issues: incidents.filter((r) => r.day === day).length,
  }));
  const current = daily.slice(period),
    previous = daily.slice(0, period);
  const totals = (set: typeof daily) => ({
    reports: set.some((t) => t.reports === null)
      ? null
      : set.reduce((n, t) => n + (t.reports ?? 0), 0),
    issues: set.reduce((n, t) => n + t.issues, 0),
  });
  return {
    current,
    previous: totals(previous),
    ...totals(current),
    open,
    age: median(open.map((r) => days(r.day))),
    ack: median(intervals(incidents, (r) => r.ack)),
    resolution: median(intervals(incidents, (r) => r.resolved ?? r.closed)),
  };
}
export function distribution(rows: Item[], by: (item: Item) => string) {
  const counts = new Map<string, number>();
  for (const r of rows) {
    const k = by(r);
    counts.set(k, (counts.get(k) ?? 0) + 1);
  }
  return Array.from(counts).sort((a, b) => b[1] - a[1]);
}
export const canonical = (r: Item) => !r.mergedInto && r.state !== "Duplicate" && !r.inbound;
export function intervals(
  rows: Item[],
  end: (r: Item) => string | undefined,
  start: (r: Item) => string | undefined = (r) => r.day,
) {
  return rows.flatMap((r) => {
    const a = start(r),
      b = end(r);
    if (!a || !b) return [];
    const n = days(a, b);
    return Number.isFinite(n) && n >= 0 ? [n] : [];
  });
}
export const percent = (n: number, d: number) => (d ? Math.round((n * 1000) / d) / 10 : null);
export function p90(series: number[]) {
  return series.toSorted((a, b) => a - b)[Math.ceil(series.length * 0.9) - 1] ?? null;
}
export function repairCost(approved: Item[]) {
  return approved.length && approved.every((r) => r.cost != null)
    ? approved.reduce((n, r) => n + r.cost!, 0) / approved.length
    : null;
}
