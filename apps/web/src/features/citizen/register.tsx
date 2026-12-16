"use client";
import Link from "next/link";
import { useState } from "react";
import { SearchInput, Select, Button, TextLink } from "@/components/ui/controls";
import { Notice } from "@/components/ui/feedback";
import { Confirm } from "@/components/ui/overlays";
import { Submission } from "@/features/reporting/controls";
import { categories } from "@/features/reporting/taxonomy";
import { useCitizen } from "./area";
import type { LocalDraft } from "@/lib/persistence/drafts";
import { deliver } from "./delivery";
import { ReportRow, titleFor, date } from "./common";

function DeviceRecord({ item }: { item: LocalDraft }) {
  const w = useCitizen();
  const [busy, setBusy] = useState(false);
  const conflict = item.sync.state === "conflict";
  const missing = item.observation?.media.length;
  async function retry() {
    setBusy(true);
    w.setError("");
    try {
      await deliver(w, item);
    } catch (e) {
      w.setError(e instanceof Error ? e.message : "Could not sync. Review this draft.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="rw-stack cw-section">
      <h3>{titleFor(item.categoryId)}</h3>
      <small>
        {item.observation?.road} · {date(item.updatedAt)}
      </small>
      <Submission sync={busy ? { state: "synchronizing" } : item.sync} />
      {missing ? (
        <p>Reattach {missing} missing files before submitting or remove them in review.</p>
      ) : null}
      {conflict && (
        <p>
          Check your accepted reports first. Keep this device copy for editing or discard it. No
          server record was overwritten.
        </p>
      )}
      {!busy && (
        <div className="rw-actions">
          <TextLink href={"/citizen/report?draft=" + item.id}>Continue draft</TextLink>
          {item.sync.state !== "local-draft" && (
            <>
              {!missing && !conflict && (
                <Button disabled={w.offline} onClick={retry}>
                  Retry now
                </Button>
              )}
              <Button
                variant="outline"
                onClick={() => w.local({ ...item, sync: { state: "local-draft" } })}
              >
                Cancel queue
              </Button>
            </>
          )}
          <Confirm
            trigger={<Button variant="quiet">Delete draft</Button>}
            title="Delete this local report?"
            description="The unsent copy and any pending retry will be removed from this device."
            action="Delete"
            onConfirm={() => void w.local(item, true)}
          />
        </div>
      )}
    </section>
  );
}
export default function Register() {
  const {
    data: { reports },
    items,
  } = useCitizen();
  const [term, setTerm] = useState(""),
    [status, setStatus] = useState(""),
    [category, setCategory] = useState("");
  const filtered = reports.filter(
    (r) =>
      (!category || r.observation.category === category) &&
      (!status || r.status === status) &&
      [r.reference, r.observation.road, r.observation.subtype, titleFor(r.observation.category)]
        .join(" ")
        .toLowerCase()
        .includes(term.toLowerCase().trim()),
  );
  return (
    <div className="rw-stack">
      <div className="rw-between">
        <h1>My reports</h1>
        <Link href="/citizen/report" className="rw-btn" data-variant="primary">
          Report an issue
        </Link>
      </div>
      <div className="cw-columns">
        <section className="rw-stack">
          <SearchInput
            aria-label="Search my reports"
            placeholder="Reference, issue or road"
            value={term}
            onChange={(e) => setTerm(e.target.value)}
          />
          <div className="cw-tools">
            <Select
              value={status}
              aria-label="Report status"
              onChange={(e) => setStatus(e.target.value)}
            >
              <option value="">All statuses</option>
              {Array.from(new Set(reports.map((r) => r.status))).map((s) => (
                <option key={s} value={s}>
                  {s} ({reports.filter((r) => r.status === s).length})
                </option>
              ))}
            </Select>
            <Select
              value={category}
              aria-label="Report category"
              onChange={(e) => setCategory(e.target.value)}
            >
              <option value="">All categories</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.title}
                </option>
              ))}
            </Select>
          </div>
          <p role="status">
            {filtered.length} of {reports.length} submitted reports
          </p>
          <div>
            {filtered.map((r) => (
              <ReportRow key={r.id} report={r} />
            ))}
          </div>
          {!filtered.length && (
            <Notice state="empty">
              {reports.length
                ? "Change your filters or search."
                : "Accepted reports will appear here."}
            </Notice>
          )}
        </section>
        <aside id="device" className="cw-aside">
          <h2>On this device</h2>
          {!items.length ? (
            <p>No saved drafts or pending submissions.</p>
          ) : (
            items.map((d) => <DeviceRecord item={d} key={d.id} />)
          )}
          <small>
            Retries run while this page is open and connected. Sign-out clears this account’s local
            drafts and queue.
          </small>
        </aside>
      </div>
    </div>
  );
}
