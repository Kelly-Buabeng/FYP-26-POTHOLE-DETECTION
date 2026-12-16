import type { ReactNode } from "react";
import { AlertCircle, CheckCircle, Info, WifiOff, Lock, TriangleAlert } from "lucide-react";
import { Button } from "./controls";
const states = {
  loading: "Loading",
  empty: "No results",
  error: "Unable to load",
  success: "Saved",
  warning: "Attention",
  info: "Information",
  restricted: "Access restricted",
  unavailable: "Data unavailable",
  partial: "Partial data",
  stale: "Out of date",
  offline: "Offline",
  conflict: "Changes conflict",
  expired: "Session expired",
};
export function Notice({
  state,
  children,
  retry,
  title,
}: {
  state: keyof typeof states;
  children?: ReactNode;
  retry?: () => void;
  title?: string;
}) {
  const error = ["error", "conflict", "expired"].includes(state);
  const caution = ["warning", "partial", "offline", "stale", "unavailable"].includes(state);
  const Icon = error
    ? AlertCircle
    : state === "offline"
      ? WifiOff
      : state === "restricted"
        ? Lock
        : state === "success"
          ? CheckCircle
          : caution
            ? TriangleAlert
            : Info;
  return (
    <div
      role={error ? "alert" : "status"}
      className="rw-notice"
      data-tone-kind={
        error ? "negative" : caution ? "warning" : state === "success" ? "positive" : "info"
      }
    >
      <Icon size={19} aria-hidden />
      <div>
        <b>{title ?? states[state]}</b>
        {children && <div>{children}</div>}
        {retry && (
          <Button variant="outline" onClick={retry}>
            Retry
          </Button>
        )}
      </div>
    </div>
  );
}
export function Skeleton() {
  return <div aria-hidden className="rw-skeleton" />;
}
export function Progress({ label, value }: { label: string; value?: number }) {
  return (
    <label className="rw-label">
      {label}
      <progress max={100} value={value} />
    </label>
  );
}
export function Steps({ labels, current }: { labels: readonly string[]; current: number }) {
  return (
    <ol className="rw-steps">
      {labels.map((label, i) => (
        <li key={label} aria-current={i === current ? "step" : undefined}>
          {i + 1}. {label}
        </li>
      ))}
    </ol>
  );
}
