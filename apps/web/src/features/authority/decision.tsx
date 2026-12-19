"use client";
import { useState, useRef } from "react";
import { Button, Select, Input, Textarea } from "@/components/ui/controls";
import { operations, type Field } from "./actions";
import { choices, type Values, type Command } from "./service";
import type { Item } from "./domain";
import type { MockSession } from "@/features/authentication/models";
import { categories } from "@/features/reporting/taxonomy";
const labels: Record<Field, string> = {
  delivery: "Simulation outcome",
  type: "Work type",
  title: "Name or reference",
  candidate: "Assign to",
  date: "Scheduled date",
  until: "Expiry · GMT",
  severity: "Physical severity",
  priority: "Operational priority",
  category: "Reporting category",
  link: "Related record",
  evidence: "Evidence reference",
  quantity: "Quantity",
  cost: "Amount in GHS",
  percent: "Progress (%)",
  target: "Transfer destination",
  role: "Proposed role",
  permission: "Delegated permission · Coastal register",
  scope: "Specific scope",
  road: "Road or landmark",
  policy: "Proposed rule",
  version: "Previous version",
  dependency: "Dependency (optional)",
  audience: "Audience",
};
export function Decision({
  item,
  session,
  rows,
  perform,
}: {
  item: Item;
  session: MockSession;
  rows: Item[];
  perform: (command: Command) => void;
}) {
  const actions = operations(session, item);
  const [action, select] = useState(""),
    [error, setError] = useState(""),
    [review, setReview] = useState<Command>();
  const ok = useRef<HTMLButtonElement>(null);
  const chosen = actions.find((a) => a.label === action) ?? actions[0];
  if (!chosen) return <p>No further action is available in this role or state.</p>;
  return (
    <form
      id="decision"
      tabIndex={-1}
      className="au-form rw-stack"
      onSubmit={(e) => {
        e.preventDefault();
        setError("");
        if (review) {
          try {
            perform(review);
            setReview(undefined);
          } catch (err) {
            setError(err instanceof Error ? err.message : "Unable to record change.");
            setReview(undefined);
          }
          return;
        }
        const data = new FormData(e.currentTarget),
          values: Values = {};
        for (const f of chosen.fields) {
          const val = String(data.get(f) ?? "").trim();
          values[f] = f === "until" ? val + ":00Z" : val;
        }
        setReview({
          id: item.id,
          kind: item.kind,
          version: item.version,
          action: chosen.label,
          reason: String(data.get("reason")).trim(),
          values,
          key: crypto.randomUUID(),
        });
        requestAnimationFrame(() => ok.current?.focus());
      }}
    >
      <h2>{item.id === "new" ? chosen.label : "Record a decision"}</h2>
      <label>
        Action
        <Select
          aria-label="Action"
          disabled={!!review}
          value={chosen.label}
          onChange={(e) => {
            select(e.target.value);
            setError("");
          }}
        >
          {actions.map((a) => (
            <option key={a.label}>{a.label}</option>
          ))}
        </Select>
      </label>
      <fieldset className="rw-stack" disabled={!!review} key={chosen.label}>
        {chosen.fields.map((f) => {
          const opts = choices(f, item, chosen.label, rows);
          return (
            <label key={f}>
              {labels[f]}
              {opts ? (
                <Select name={f} required={f !== "dependency"} defaultValue="">
                  <option value="">{f === "dependency" ? "None" : "Choose…"}</option>
                  {opts.map((v) => {
                    const ref = rows.find((r) => r.id === v);
                    return (
                      <option value={v} key={v}>
                        {ref
                          ? v + " · " + ref.title + " · " + ref.state
                          : f === "category"
                            ? v + " · " + categories.find((c) => c.id === v)?.title
                            : v}
                      </option>
                    );
                  })}
                </Select>
              ) : (
                <Input
                  name={f}
                  required
                  type={
                    f === "date"
                      ? "date"
                      : f === "until"
                        ? "datetime-local"
                        : ["cost", "quantity", "percent", "version"].includes(f)
                          ? "number"
                          : "text"
                  }
                  step={f === "cost" ? "0.01" : undefined}
                />
              )}
            </label>
          );
        })}
        <label>
          {item.kind === "communications" && item.id === "new"
            ? "Template text"
            : "Reason or findings"}
          <Textarea name="reason" required placeholder="Use fictional information only." />
        </label>
      </fieldset>
      {chosen.fields.includes("evidence") && (
        <small>
          Refer to a synthetic field sheet or photo. Originals stay outside this simulation.
        </small>
      )}
      {review ? (
        <>
          <p role="status">
            {review.action} · {item.state} → {chosen.next ?? "Update record"} · v{item.version}.
            This records a simulated decision with your identity.
          </p>
          <div className="rw-actions">
            <Button variant="outline" onClick={() => setReview(undefined)}>
              Edit
            </Button>
            <button
              ref={ok}
              className="rw-btn"
              data-variant="primary"
              data-size="regular"
              type="submit"
            >
              Confirm decision
            </button>
          </div>
        </>
      ) : (
        <Button type="submit">Review decision</Button>
      )}
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
