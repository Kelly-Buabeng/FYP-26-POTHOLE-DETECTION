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
    ack: median(incidents.filter((r) => r.ack).map((r) => days(r.day, r.ack))),
    resolution: median(incidents.filter((r) => r.closed).map((r) => days(r.day, r.closed))),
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
