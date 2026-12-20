import { useState } from "react";
import type { MockSession } from "@/features/authentication/models";
import { useFoundation } from "@/components/providers";
import { Button, Input } from "@/components/ui/controls";
import { authorityService } from "./service";
import { csvCell } from "./export";
import { allowed, today } from "./domain";
import { defaults, inPeriod, validWindow } from "./filters";
export default function AuditExport({ session, query }: { session: MockSession; query: string }) {
  const { store } = useFoundation(),
    [message, notify] = useState("");
  return (
    <details className="au-disclosure">
      <summary>Export approved audit fields</summary>
      <form
        className="rw-stack"
        onSubmit={(e) => {
          e.preventDefault();
          try {
            const s = store.getState().session;
            if (
              !s ||
              s !== session ||
              !allowed(s, "audit.view") ||
              !allowed(s, "audit.export", undefined, false, "report")
            )
              throw Error("Audit export denied.");
            const form = new FormData(e.currentTarget),
              c = { ...defaults, from: String(form.get("from")), to: String(form.get("to")) };
            if (!validWindow(c)) throw Error("Check the selected dates.");
            const { history } = authorityService.read(s),
              generated = new Date().toISOString();
            const rows = history.filter(
              (v) =>
                [v.actor, v.action, v.record, v.scope]
                  .join(" ")
                  .toLowerCase()
                  .includes(query.toLowerCase()) &&
                inPeriod(c, v.at.slice(0, 10) > today ? today : v.at.slice(0, 10)),
            );
            if (!rows.length) throw Error("No matching events.");
            const csv = [
              [
                "Scope",
                "Event UTC",
                "Action",
                "Record",
                "Version",
                "From",
                "Through",
                "Generated UTC",
                "Provenance",
              ],
              ...rows.map((v) => [
                v.scope,
                v.at,
                v.action,
                v.record,
                v.version,
                c.from,
                c.to,
                generated,
                "Synthetic office v1",
              ]),
            ]
              .map((r) => r.map(csvCell).join(","))
              .join("\r\n");
            const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" })),
              link = document.createElement("a");
            authorityService.recordRelease(s, "Audit download", rows.length);
            link.href = url;
            link.download = "roadwatch-audit.csv";
            link.click();
            setTimeout(() => URL.revokeObjectURL(url), 1000);
            notify(rows.length + " events requested.");
          } catch (error) {
            notify(error instanceof Error ? error.message : "Retry audit export.");
          }
        }}
      >
        <p>
          Current search and selected event dates · synthetic internal review only. Actor and reason
          fields excluded.
        </p>
        <div className="rw-actions">
          <label>
            From
            <Input type="date" name="from" defaultValue={defaults.from} max={today} required />
          </label>
          <label>
            Through
            <Input type="date" name="to" defaultValue={today} max={today} required />
          </label>
        </div>
        <label>
          <input type="checkbox" required /> Confirm audit purpose and scope
        </label>
        <Button type="submit">Download audit CSV</Button>
        <p role="status">{message}</p>
      </form>
    </details>
  );
}
