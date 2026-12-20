"use client";
import Link from "next/link";
import { Map, Plus, ArrowRight } from "lucide-react";
import { useCitizen } from "./area";
import { ReportRow, LocalSummary } from "./common";
import { places } from "./service";
import { ReportingGuidance } from "@/features/reporting/controls";
export default function Overview() {
  const {
    data: { prefs, reports },
    scenario,
  } = useCitizen();
  const area = prefs.saved[0];
  const nearby =
    scenario === "partial" || scenario === "empty" ? [] : places.filter((p) => p.area === area);
  const work =
    nearby.find((p) => p.maintenance && p.stage === "In progress") ??
    nearby.find((p) => p.maintenance);
  return (
    <>
      <div className="rw-between cw-intro">
        <div>
          <p>Wednesday, 16 December · Simulation</p>
          <h1>Good morning, {prefs.name}</h1>
        </div>
        <Link className="rw-btn" data-size="large" data-variant="primary" href="/citizen/report">
          <Plus size={18} aria-hidden />
          Report an issue
        </Link>
      </div>
      <div className="cw-columns">
        <section>
          <div className="rw-between">
            <h2>My reports</h2>
            <Link className="site-next" href="/citizen/reports">
              View all <ArrowRight size={16} aria-hidden />
            </Link>
          </div>
          {reports.length ? (
            <>
              <p>
                {reports.length} submitted ·{" "}
                {reports.filter((r) => r.status === "Resolution verified").length} verified repair
                {reports.filter((r) => r.status === "Resolution verified").length === 1 ? "" : "s"}
              </p>
              {reports.slice(0, 3).map((r) => (
                <ReportRow key={r.id} report={r} />
              ))}
            </>
          ) : (
            <p>
              Nothing submitted yet. Start with what you saw and where. You can save a draft before
              sending.
            </p>
          )}
          <LocalSummary />
        </section>
        <aside className="cw-aside">
          <div className="rw-between">
            <h2>Near you</h2>
            <Link className="site-next" href="/citizen/explore">
              Explore area <ArrowRight size={16} aria-hidden />
            </Link>
          </div>
          <Link
            className="cw-row"
            href={"/citizen/explore" + (area ? "?area=" + encodeURIComponent(area) : "")}
          >
            <Map size={21} aria-hidden />
            <span>
              <b>{area ? area + ", Accra" : "Set a saved area"}</b>
              <small>
                {nearby.length
                  ? nearby.length + " issues in this saved area"
                  : "Nearby updates unavailable"}
              </small>
            </span>
            <ArrowRight className="cw-end" size={17} aria-hidden />
          </Link>
          <section>
            <h3>Maintenance update</h3>
            <p>{work?.maintenance ?? "No current schedule for this area."}</p>
            <small>Fixture updated at 09:00 GMT</small>
          </section>
          <details>
            <summary>Safe reporting</summary>
            <ReportingGuidance />
          </details>
        </aside>
      </div>
    </>
  );
}
