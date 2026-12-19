"use client";
import { useSearchParams } from "next/navigation";
import dynamic from "next/dynamic";
import Link from "next/link";
import { useState } from "react";
import { SlidersHorizontal } from "lucide-react";
import { Button, Input, Select } from "@/components/ui/controls";
import type { MockSession } from "@/features/authentication/models";
import { authorityService, type Snapshot } from "./service";
import { allowed, today } from "./domain";
import { domains, available, analyse, type Domain } from "./analysis";
import {
  parseFilters,
  serialize,
  keys,
  dimensions,
  attributes,
  validWindow,
  previous,
  defaults,
  scopeLabel,
  type Criteria,
} from "./filters";
import { Highlights, Explore, Scenario } from "./panels";
import "./intelligence.css";
const Geography = dynamic(() => import("./geography"), {
  ssr: false,
  loading: () => <p role="status">Preparing geography…</p>,
});
const Reports = dynamic(() => import("./reports"), {
  loading: () => <p role="status">Loading report catalogue…</p>,
});
export default function Intelligence({
  session: s,
  data,
  reporting,
  scenario,
}: {
  session: MockSession;
  data: Snapshot;
  reporting: boolean;
  scenario: string;
}) {
  const q = useSearchParams(),
    [show, toggle] = useState(false);
  const list = available(s).filter(
    (k) => !reporting || !["geography", "forecast", "decisions"].includes(k),
  );
  const k = list.find((d) => q.get("view") === d) ?? list[0];
  if (!k || (q.has("view") && q.get("view") !== k))
    return (
      <>
        <h1>View unavailable</h1>
        <Link href="/authority/intelligence">Open permitted views</Link>
      </>
    );
  const c = parseFilters(new URLSearchParams(q), data.rows);
  const url = (next: Criteria, domain: Domain) => "?view=" + domain + "&" + serialize(next);
  function change(next: Criteria, domain = k) {
    window.history.replaceState(null, "", location.pathname + url(next, domain));
  }
  const health = scenario === "Normal" || scenario === "Stale";
  const valid = validWindow(c) && !Object.values(c).includes("Unavailable scope");
  function get(f: Criteria) {
    return analyse(data, f, k, health ? authorityService.participation(s, f) : null);
  }
  const a = valid && health ? get(c) : null,
    b = a && c.compare ? get(previous(c)) : undefined,
    drill = allowed(s, "analytics.drilldown");
  const active = keys.filter((key) => c[key]);
  const special = ["geography", "forecast", "decisions"].includes(k);
  return (
    <div className="in-centre">
      <div className="au-title">
        <div>
          <h1>{reporting ? "Report centre" : domains[k]}</h1>
          <small>Coastal portfolio · Simulated data · {today} GMT</small>
        </div>
        <div className="rw-actions">
          <Select
            aria-label={reporting ? "Report catalogue" : "Analytical domain"}
            value={k}
            onChange={(e) => change(c, e.target.value as Domain)}
          >
            {list.map((d) => (
              <option key={d} value={d}>
                {domains[d]}
              </option>
            ))}
          </Select>
          <Button variant="outline" aria-expanded={show} onClick={() => toggle(!show)}>
            <SlidersHorizontal size={16} /> Filters{active.length ? " · " + active.length : ""}
          </Button>
        </div>
      </div>
      {show && (
        <section aria-label="Analysis filters" className="in-filters">
          <label>
            From
            <Input
              type="date"
              max={today}
              value={c.from}
              onChange={(e) => change({ ...c, from: e.target.value })}
            />
          </label>
          <label>
            Through
            <Input
              type="date"
              max={today}
              value={c.to}
              onChange={(e) => change({ ...c, to: e.target.value })}
            />
          </label>
          {keys.map((key) => {
            const options = Array.from(
              new Set(data.rows.map((r) => attributes(r)[key]).filter(Boolean)),
            ).sort();
            return options.length ? (
              <label key={key}>
                {dimensions[key]}
                <Select
                  value={c[key] ?? ""}
                  onChange={(e) => change({ ...c, [key]: e.target.value })}
                >
                  <option value="">All in scope</option>
                  {options.map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </Select>
              </label>
            ) : null;
          })}
          <label>
            <input
              type="checkbox"
              checked={c.compare}
              onChange={(e) => change({ ...c, compare: e.target.checked })}
            />{" "}
            Compare prior period
          </label>
        </section>
      )}
      <div className="in-scope">
        <span>
          {scopeLabel(c)}
          {b ? " · Previous " + previous(c).from + " – " + previous(c).to : ""}
        </span>
        <button type="button" onClick={() => change(defaults)}>
          Reset
        </button>
      </div>
      {!valid ? (
        <p role="alert">Check the scope and choose up to 366 days ending by {today}.</p>
      ) : !a ? (
        <p role="status">
          Complete records unavailable. Restore the normal workspace to calculate measures.
        </p>
      ) : !a.rows.length ? (
        <p>No records match this combination. Reset the filters to review the portfolio.</p>
      ) : (
        <>
          {reporting ? (
            <Reports
              key={url(c, k)}
              session={s}
              data={a}
              prior={b}
              k={k}
              c={c}
              stamp={data.stamp}
              normal={scenario === "Normal"}
            />
          ) : k === "geography" ? (
            <Geography key={url(c, k)} data={a} prior={b} drill={drill} />
          ) : special ? (
            c.to !== today ? (
              <p>Scenarios require the current cutoff.</p>
            ) : (
              <Scenario data={a} decision={k === "decisions"} drill={drill} />
            )
          ) : (
            <>
              <Highlights data={a} prior={b} k={k} c={c} />
              <Explore rows={a.detail} drill={drill} />
            </>
          )}
          {!special && (
            <Link
              className="rw-link in-cross"
              href={(reporting ? "/authority/intelligence" : "/authority/reports") + url(c, k)}
            >
              {reporting ? "Back to analytics" : "Configure report"}
            </Link>
          )}
          <small className="in-source">
            Source · simulated office register v1 · last recorded event {data.stamp}. Current
            classifications apply to both periods. Reporting density alone cannot establish
            condition or cause.
          </small>
        </>
      )}
    </div>
  );
}
