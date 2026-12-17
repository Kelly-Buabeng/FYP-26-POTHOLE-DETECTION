import type { ReactNode } from "react";
import { Hint } from "../ui/overlays";
import { Button } from "../ui/controls";
import { Notice } from "../ui/feedback";
export function Metric({
  label,
  value,
  unit,
  scope,
  comparison,
}: {
  label: string;
  value: number | null;
  unit: string;
  scope: string;
  comparison?: string;
}) {
  return (
    <div className="rw-kpi">
      <b>{label}</b>
      <strong>{value === null ? "—" : value.toLocaleString("en-GH")}</strong>
      <small>
        {value === null ? "Unavailable" : unit} · {scope}
      </small>
      {value !== null && comparison && <small>{comparison}</small>}
    </div>
  );
}
type Provenance = {
  source: string;
  kind: "Observed" | "Estimated" | "Simulated" | "Predicted";
  period: string;
  freshness: string;
  uncertainty?: string;
};
export function Chart({
  title,
  legend,
  meta,
  children,
  alternative,
  state = "complete",
  retry,
}: {
  title: string;
  legend: readonly string[];
  meta: Provenance;
  children: ReactNode;
  alternative: ReactNode;
  state?: "complete" | "partial" | "stale" | "loading" | "error" | "unavailable";
  retry?: () => void;
}) {
  return (
    <figure className="rw-stack">
      <figcaption className="grid gap-1">
        <h2>{title}</h2>
        <small>
          <b>{meta.kind}</b> · {meta.source} · {meta.period}
        </small>
        <small>
          {meta.freshness}
          {meta.uncertainty && " · " + meta.uncertainty}
        </small>
      </figcaption>
      {state !== "complete" && <Notice state={state} retry={retry} />}
      {["complete", "partial", "stale"].includes(state) && (
        <>
          <ul className="rw-actions rw-legend">
            {legend.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ul>
          {children}
          <details>
            <summary>View data table</summary>
            {alternative}
          </details>
        </>
      )}
    </figure>
  );
}
export function ChartValue({ label, detail }: { label: string; detail: string }) {
  return (
    <Hint
      text={detail}
      trigger={
        <Button variant="quiet" aria-label={label + " " + detail}>
          {label}
        </Button>
      }
    />
  );
}
