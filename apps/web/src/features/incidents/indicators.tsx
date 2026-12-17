import type { Incident } from "./models";
import { Details } from "@/components/patterns/details";
const levels = { Minor: 1, Low: 2, Moderate: 3, High: 4, Critical: 5 };
export function Severity({ value }: { value: Incident["severity"] }) {
  return value ? (
    <strong style={{ color: "var(--" + value.toLowerCase() + ")" }}>
      {levels[value]} · {value}
    </strong>
  ) : (
    <span>Unknown severity</span>
  );
}
export function Priority({ value }: { value: Incident["priority"] }) {
  return value ? (
    <div>
      <strong style={{ color: "var(--priority)" }}>{value.label}</strong>
      <small>{value.reason}</small>
    </div>
  ) : (
    <span>Pending review</span>
  );
}
export function Assignment({ team, owner }: { team: string | null; owner: string | null }) {
  return <Details items={{ Team: team, Assignee: owner ?? "Unassigned" }} />;
}
