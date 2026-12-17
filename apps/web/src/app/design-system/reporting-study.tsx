"use client";
import { useState } from "react";
import {
  CategoryFields,
  EvidenceInput,
  LocationField,
  ReportingGuidance,
  Submission,
} from "@/features/reporting/controls";
import { CategoryIcon } from "@/features/reporting/category-icon";
import { categories, type CategoryId } from "@/features/reporting/taxonomy";
import { Steps } from "@/components/ui/feedback";
import type { LocalDraft } from "@/lib/persistence/drafts";
const examples: Partial<Record<CategoryId, string[]>> = {
  RW04: ["Blocked gutter", "Collapsed drain"],
  RW01: ["Pothole", "Crack"],
};
const sync: LocalDraft["sync"][] = [
  { state: "local-draft" },
  { state: "queued" },
  { state: "synchronizing" },
  { state: "conflict", serverVersion: 2 },
  { state: "failed", reason: "Network" },
];
export function ReportingStudy() {
  const [category, setCategory] = useState<CategoryId>("RW04");
  const [subtype, setSubtype] = useState("Blocked gutter");
  const [location, setLocation] = useState("Ring Road West");
  const [file, setFile] = useState<File | null>(null);
  return (
    <div className="rw-stack">
      <div className="rw-grid">
        <section className="rw-stack">
          <h2>Report details</h2>
          <Steps labels={["Issue", "Details", "Review"]} current={1} />
          <CategoryFields
            category={category}
            subtype={subtype}
            subtypes={examples[category] ?? []}
            onChange={(id, name) => {
              setCategory(id);
              setSubtype(name);
            }}
          />
          <LocationField value={location} onChange={setLocation} accuracy={null} />
          <EvidenceInput file={file} onChange={setFile} maxBytes={5_000_000} />
          <ReportingGuidance />
        </section>
        <section className="rw-stack">
          <h2>Local states</h2>
          {sync.map((s) => (
            <Submission key={s.state} sync={s} />
          ))}
          <p>Acceptance requires a server reference.</p>
        </section>
      </div>
      <h2>Category registry</h2>
      <ul className="rw-grid">
        {categories.map((c) => (
          <li key={c.id} className="flex gap-3 items-center text-sm">
            <CategoryIcon id={c.id} />
            <small className="shrink-0">{c.id}</small>
            {c.title}
          </li>
        ))}
      </ul>
    </div>
  );
}
