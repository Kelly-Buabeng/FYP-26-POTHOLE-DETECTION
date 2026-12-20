import type { ReactNode } from "react";
export function Details({ items }: { items: Record<string, ReactNode> }) {
  return (
    <dl className="rw-details">
      {Object.entries(items).map(([label, value]) => (
        <div key={label}>
          <dt>{label}</dt>
          <dd>{value ?? "Unavailable"}</dd>
        </div>
      ))}
    </dl>
  );
}
export function Timeline({ events }: { events: { id: string; label: string; time: string }[] }) {
  return (
    <ol className="rw-timeline">
      {events.map((e) => (
        <li key={e.id}>
          <b>{e.label}</b>
          <small>{e.time}</small>
        </li>
      ))}
    </ol>
  );
}
export function Status({
  label,
  tone,
}: {
  label: string;
  tone:
    | "scheduled"
    | "working"
    | "completed"
    | "verified"
    | "pending"
    | "closed"
    | "negative"
    | "info"
    | "positive"
    | "warning";
}) {
  return <strong style={{ color: "var(--" + tone + ")" }}>{label}</strong>;
}
