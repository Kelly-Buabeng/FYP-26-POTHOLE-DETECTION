"use client";
import { useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Button, Choice, SearchInput, Select, TextLink } from "@/components/ui/controls";
import { Panel } from "@/components/ui/overlays";
import { Notice } from "@/components/ui/feedback";
import { categories } from "@/features/reporting/taxonomy";
import { StudyMap } from "./location";
import { areas, places, type Place } from "./service";
import { useCitizen } from "./area";
import { date, titleFor } from "./common";
export function toggleItem(items: string[], value: string) {
  return items.includes(value) ? items.filter((x) => x !== value) : [...items, value];
}
function Comparison({ rows }: { rows: Place[] }) {
  return (
    <details>
      <summary>Issue concentrations · compare areas and periods</summary>
      <p>
        Distinct visible issues updated in each period · December 2026. These simulated counts
        reflect current filters, not road quality or risk. No coverage estimate is available.
      </p>
      {areas.map((area) => {
        const slice = rows.filter((p) => p.area === area);
        return (
          <section className="cw-section" key={area}>
            <h3>{area}</h3>
            {slice.length > 0 && (
              <div>
                <div
                  aria-hidden
                  className="cw-bar"
                  style={{ width: (slice.length / rows.length) * 100 + "%" }}
                />
                <small>
                  {slice.length} of {rows.length} filtered issues updated 1–16 Dec 2026
                </small>
              </div>
            )}
            <p>
              {slice.length
                ? "1–9 Dec · " +
                  slice.filter((p) => p.day < "2026-12-10").length +
                  " issues / 10–16 Dec · " +
                  slice.filter((p) => p.day >= "2026-12-10").length +
                  " issues"
                : "No matching data"}
            </p>
          </section>
        );
      })}
    </details>
  );
}
export default function Explore() {
  const w = useCitizen(),
    { prefs } = w.data;
  const search = useSearchParams();
  const [area, setArea] = useState(search.get("area") ?? ""),
    [term, setTerm] = useState(""),
    [category, setCategory] = useState(""),
    [severity, setSeverity] = useState(""),
    [status, setStatus] = useState(""),
    [view, setView] = useState("All issues");
  const [active, select] = useState<Place>(),
    [map, show] = useState(!prefs.saveData),
    [sheet, open] = useState(false);
  const rows = useMemo(
    () =>
      w.scenario === "empty"
        ? []
        : places.filter(
            (p) =>
              (!area || area === p.area) &&
              (!category || p.category === category) &&
              (!severity || severity === p.severity) &&
              (!status || p.stage === status) &&
              [p.title, p.area, p.road, titleFor(p.category)]
                .join(" ")
                .toLowerCase()
                .includes(term.trim().toLowerCase()) &&
              (view === "Maintenance"
                ? !!p.maintenance
                : view === "Conditions"
                  ? !!p.condition
                  : view === "Following"
                    ? prefs.following.includes(p.id)
                    : view === "Resolved"
                      ? p.stage === "Resolution verified"
                      : true),
          ),
    [area, category, severity, status, term, view, prefs.following, w.scenario],
  );
  const selected = rows.find((r) => r.id === active?.id);
  const list = (
    <div>
      {rows.map((p, i) => (
        <button
          type="button"
          key={p.id}
          className="cw-row"
          aria-pressed={selected === p}
          onClick={() => {
            select(p);
            open(false);
          }}
        >
          <b>{i + 1}</b>
          <span>
            <b>{p.title}</b>
            <small>
              {p.road} · {p.area}
            </small>
            <small>
              {p.stage} · {p.severity ?? "Severity unknown"}
            </small>
            {view === "Maintenance" && <small>{p.maintenance}</small>}
            {view === "Conditions" && <small>{p.condition}</small>}
          </span>
        </button>
      ))}
    </div>
  );
  return (
    <div className="rw-stack">
      <div className="rw-between">
        <h1>Explore</h1>
        <Choice kind="switch" label="Show map" checked={map} onChange={() => show(!map)} />
      </div>
      <small>
        Simulated Accra area · Updated 16 Dec 2026. Saved areas are a manual alternative to device
        location.
      </small>
      <div className="cw-tools">
        <SearchInput
          aria-label="Search issues"
          placeholder="Road, area or issue"
          value={term}
          onChange={(e) => setTerm(e.target.value)}
        />
        <Select
          aria-label="Information layer"
          value={view}
          onChange={(e) => setView(e.target.value)}
        >
          {["All issues", "Conditions", "Maintenance", "Resolved", "Following"].map((v) => (
            <option key={v}>{v}</option>
          ))}
        </Select>
      </div>
      <details>
        <summary>
          Filters and saved areas ·{" "}
          {[area, category, severity, status].filter(Boolean).join(" · ") || "All"}
        </summary>
        <div className="cw-tools">
          <Select aria-label="Area" value={area} onChange={(e) => setArea(e.target.value)}>
            <option value="">All areas</option>
            {areas.map((a) => (
              <option key={a} value={a}>
                {a}
                {prefs.saved.includes(a) ? " · saved" : ""}
              </option>
            ))}
          </Select>
          <Select
            aria-label="Issue category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            <option value="">All categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.title}
              </option>
            ))}
          </Select>
          <Select
            aria-label="Severity"
            value={severity}
            onChange={(e) => setSeverity(e.target.value)}
          >
            <option value="">All severities</option>
            {["Minor", "Low", "Moderate", "High", "Critical"].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </Select>
          <Select aria-label="Status" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            {[...new Set(places.map((p) => p.stage))].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </Select>
        </div>
      </details>
      <div className="rw-between">
        <p role="status">{rows.length} matching issues</p>
        {area && areas.includes(area) && (
          <Button
            variant="outline"
            onClick={() =>
              w.change("citizen_account.manage", (d) => {
                d.prefs.saved = toggleItem(d.prefs.saved, area);
              })
            }
          >
            {prefs.saved.includes(area) ? "Remove saved area" : "Save area"}
          </Button>
        )}
      </div>
      {view === "Conditions" && (
        <p>
          Only supplied local observations are shown. Routes without inspection information have
          unknown condition. Counts do not measure road quality.
        </p>
      )}
      {!rows.length ? (
        <Notice state="empty">Change the area, search or filters.</Notice>
      ) : (
        <div className={map ? "cw-columns" : ""}>
          <section className="rw-stack">
            {map && <StudyMap points={rows} active={selected?.id} choose={select} />}
            {selected && (
              <section className="cw-aside rw-stack" aria-label="Incident preview">
                <h2>{selected.title}</h2>
                <p>
                  {selected.road} · {selected.stage} · {date(selected.day)} ·{" "}
                  {selected.accuracy ? "±" + selected.accuracy + " m" : "Accuracy unknown"}
                </p>
                <p>{selected.maintenance ?? selected.condition}</p>
                <div className="rw-actions">
                  <TextLink href={"/citizen/explore/incidents/" + selected.id}>
                    Incident details
                  </TextLink>
                  <Button
                    variant="outline"
                    onClick={() => {
                      select(undefined);
                      document.querySelector<HTMLButtonElement>(".cw-results button")?.focus();
                    }}
                  >
                    Close preview
                  </Button>
                </div>
              </section>
            )}
            {map && (
              <div className="cw-sheet">
                <Panel
                  kind="sheet"
                  open={sheet}
                  onOpenChange={open}
                  title="Locations"
                  description="Select an issue to see its details."
                  trigger={<Button variant="outline">View location list</Button>}
                >
                  {list}
                </Panel>
              </div>
            )}
          </section>
          <section className="cw-results">
            <h2>Locations</h2>
            {list}
          </section>
        </div>
      )}
      <Comparison rows={rows} />
    </div>
  );
}
