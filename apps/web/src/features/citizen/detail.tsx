"use client";
import { useParams } from "next/navigation";
import { useState } from "react";
import { Button, Textarea, Select, TextLink } from "@/components/ui/controls";
import { Confirm } from "@/components/ui/overlays";
import { Notice } from "@/components/ui/feedback";
import { Details, Status, Timeline } from "@/components/patterns/details";
import { useCitizen } from "./area";
import { date, titleFor } from "./common";
import { places, type OwnedReport } from "./service";
import { EvidencePicker, type Attachment } from "./evidence";

function Actions({ report: r }: { report: OwnedReport }) {
  const w = useCitizen();
  const [kind, select] = useState("Additional evidence"),
    [note, write] = useState(""),
    [files, setFiles] = useState<Attachment[]>([]),
    [result, show] = useState("");
  const withdrawal = kind === "Withdrawal request";
  const evidence = kind === "Additional evidence";
  const allowed =
    withdrawal ||
    (evidence ? files.length > 0 && files.every((a) => a.state === "ready") : !!note.trim());
  function send() {
    const permission = withdrawal
      ? "citizen_reports.withdraw"
      : evidence
        ? "citizen_evidence.submit"
        : "citizen_review.request";
    if (!allowed) return;
    if (
      w.write(() =>
        w.service.update(r.id, permission, {
          kind,
          note: note.trim(),
          at: new Date().toISOString(),
          files: evidence ? files.map((x) => x.kind) : [],
        }),
      )
    ) {
      show(kind + " recorded for review. No incident status changed.");
      write("");
      setFiles([]);
    }
  }
  const decision = r.status === "Rejected";
  return (
    <section className="cw-aside rw-stack">
      <h2>Update this report</h2>
      <label>
        Request or observation
        <Select
          value={kind}
          onChange={(e) => {
            select(e.target.value);
            show("");
            write("");
            setFiles([]);
          }}
        >
          <option>Additional evidence</option>
          <option>Location correction</option>
          <option>Report correction</option>
          {r.incidentId && (
            <>
              <option>Still present</option>
              <option>Appears resolved</option>
              <option>Repair feedback</option>
              <option>Reassessment request</option>
            </>
          )}
          {decision && <option>Moderation appeal</option>}
          {!r.updates.some((u) => u.kind === "Withdrawal request") && (
            <option>Withdrawal request</option>
          )}
        </Select>
      </label>
      {evidence && <EvidencePicker items={files} setItems={setFiles} />}
      <label>
        {kind === "Location correction"
          ? "Corrected location and reason"
          : "Details for the reviewer"}
        <Textarea value={note} onChange={(e) => write(e.target.value)} />
      </label>
      <small>
        Simulation only. Original evidence stays unchanged. Requests cannot reopen, close or remove
        an incident. Appeals require an eligible decision.
      </small>
      {withdrawal ? (
        <Confirm
          trigger={<Button>Request withdrawal</Button>}
          title={"Request withdrawal of " + r.reference + "?"}
          description="A reviewer would consider the request. The associated issue remains on record."
          action="Confirm request"
          onConfirm={() => {
            send();
            select("Report correction");
          }}
        />
      ) : (
        <Button disabled={!allowed} onClick={send}>
          Send for review
        </Button>
      )}
      {result && <p role="status">{result}</p>}
    </section>
  );
}
export default function ReportDetail() {
  const { reportId } = useParams();
  const w = useCitizen();
  const r = w.data.reports.find((r) => r.id === reportId && r.owner === w.scope.ownerId);
  if (!r)
    return (
      <Notice state="restricted">
        Report unavailable. <TextLink href="/citizen/reports">My reports</TextLink>
      </Notice>
    );
  const o = r.observation,
    issue = places.find((p) => p.id === r.incidentId);
  return (
    <div className="rw-stack">
      <TextLink href="/citizen/reports">My reports</TextLink>
      <div className="rw-between">
        <h1>{o.subtype || titleFor(o.category)}</h1>
        <Status
          label={r.status}
          tone={r.status === "Resolution verified" ? "verified" : "pending"}
        />
      </div>
      <div className="cw-columns">
        <section className="rw-stack">
          <Details
            items={{
              Reference: r.reference,
              Submitted: date(r.submitted),
              Observed: o.observed.replace("T", " ") + " GMT",
              Category: titleFor(o.category),
              Location: [o.road, o.landmark, o.region, o.district, o.lat, o.lng]
                .filter(Boolean)
                .join(" · "),
              Source:
                o.source + " · unverified" + (o.accuracy !== null ? " ±" + o.accuracy + " m" : ""),
              Description: o.description || "None",
              Evidence: o.media.length
                ? o.media.join(", ") + " · file contents unavailable in simulation"
                : "None",
              Association: issue ? (
                <TextLink href={"/citizen/explore/incidents/" + issue.id}>
                  {issue.title} · {issue.road}
                </TextLink>
              ) : (
                "No association published"
              ),
            }}
          />
          <h2>Report history</h2>
          <Timeline
            events={r.updates.map((u, i) => ({
              id: String(i),
              label: u.kind + " · " + u.note + (u.files?.length ? " · " + u.files.join(", ") : ""),
              time: new Date(u.at).toLocaleString("en-GH", { timeZone: "Africa/Accra" }) + " GMT",
            }))}
          />
        </section>
        <Actions report={r} key={r.id} />
      </div>
    </div>
  );
}
