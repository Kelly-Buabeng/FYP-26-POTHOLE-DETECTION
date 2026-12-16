"use client";
import Link from "next/link";
import { ChevronRight, FileText } from "lucide-react";
import { CategoryIcon } from "@/features/reporting/category-icon";
import { categories, type CategoryId } from "@/features/reporting/taxonomy";
import { useCitizen } from "./area";
import type { OwnedReport } from "./service";
export const titleFor = (category: CategoryId) => categories.find((c) => c.id === category)!.title;
export function date(value: string) {
  return new Intl.DateTimeFormat("en-GH", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "Africa/Accra",
  }).format(new Date(value));
}
export function ReportRow({ report: r }: { report: OwnedReport }) {
  const o = r.observation;
  return (
    <Link className="cw-row" href={"/citizen/reports/" + r.id}>
      <span className="cw-symbol">
        <CategoryIcon id={o.category} size={21} />
      </span>
      <span>
        <b>{o.subtype || titleFor(o.category)}</b>
        <small>
          {o.road || o.landmark || "Selected point"} · {r.reference}
        </small>
      </span>
      <span className="cw-end">
        <b data-state={r.status}>{r.status}</b>
        <small>{date(r.submitted)}</small>
      </span>
      <ChevronRight size={16} aria-hidden />
    </Link>
  );
}
export function LocalSummary() {
  const { items } = useCitizen();
  if (!items.length) return null;
  const queued = items.filter((d) => d.sync.state !== "local-draft").length;
  return (
    <Link href="/citizen/reports#device" className="cw-row">
      <FileText size={18} aria-hidden />
      <b>
        {items.length - queued} saved drafts · {queued} pending
      </b>
      <small className="cw-end">On this device</small>
      <ChevronRight size={16} aria-hidden />
    </Link>
  );
}
