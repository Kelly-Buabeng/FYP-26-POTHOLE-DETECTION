"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import dynamic from "next/dynamic";
import { useState } from "react";
import { useStore } from "zustand";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ChartColumn,
  FileChartColumn,
  LayoutDashboard,
  Inbox,
  Map,
  ClipboardCheck,
  Wrench,
  CalendarDays,
  Boxes,
  UsersRound,
  ShieldCheck,
  Building2,
  UserRoundCog,
  SlidersHorizontal,
  Mail,
  Activity,
  Landmark,
  History,
  Menu,
  Bell,
  Search,
  ChevronDown,
} from "lucide-react";
import { Appearance, useAppearanceMode } from "@/components/appearance";
import { Wordmark } from "@/components/brand";
import { IconButton, Button, Input, Select } from "@/components/ui/controls";
import { Panel, Popout } from "@/components/ui/overlays";
import { useFoundation } from "@/components/providers";
import { FoundationProbe } from "@/components/foundation-probe";
import type { MockSession } from "@/features/authentication/models";
import { scopeKey } from "@/services/query-client";
import { modules, pathFor, visible, type Module, type Item } from "./domain";
import { authorityService, type Command } from "./service";
import { overdue } from "./metrics";
import { ShortList, Overview } from "./overview";
import "./workspace.css";
const Intelligence = dynamic(() => import("./intelligence"), {
  loading: () => <p role="status">Loading analysis…</p>,
});
const Register = dynamic(() => import("./register"));
const icons = {
  incidents: Inbox,
  maps: Map,
  intelligence: ChartColumn,
  reports: FileChartColumn,
  inspections: ClipboardCheck,
  maintenance: Wrench,
  schedule: CalendarDays,
  assets: Boxes,
  resources: UsersRound,
  verification: ShieldCheck,
  organizations: Building2,
  users: UserRoundCog,
  policies: SlidersHorizontal,
  communications: Mail,
  platform: Activity,
  governance: Landmark,
  audit: History,
};
const groups: [string, Module[]][] = [
  ["Workspace", ["incidents", "maps"]],
  ["Operations", ["inspections", "maintenance", "schedule"]],
  ["Infrastructure", ["assets", "resources"]],
  ["Intelligence", ["intelligence", "reports"]],
  ["Verification", ["verification"]],
  ["Management", ["organizations", "users", "policies", "communications", "platform"]],
  ["Oversight", ["governance", "audit"]],
];
export function Workspace() {
  // Keep system and storage listeners active while the account popover is closed.
  useAppearanceMode();
  const { store } = useFoundation();
  const session = useStore(store, (s) => s.session);
  return session ? <Desk s={session} key={scopeKey(session).join("-")} /> : null;
}
function Desk({ s }: { s: MockSession }) {
  const { store } = useFoundation(),
    client = useQueryClient(),
    router = useRouter(),
    path = usePathname();
  const [alertsOpen, setAlertsOpen] = useState(false);
  const [drawer, open] = useState(false),
    [scenario, setScenario] = useState("Normal"),
    [term, search] = useState(""),
    [searchOpen, setSearch] = useState(false),
    [message, notify] = useState("");
  const key = [...scopeKey(s), "authority"];
  const read = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => authorityService.load(s, signal),
    retry: false,
  });
  const nav = (Object.keys(modules) as Module[]).filter((m) => visible(s, m));
  const currentModule = nav
    .filter((m) => path === pathFor(m) || path.startsWith(pathFor(m) + "/"))
    .sort((a, b) => pathFor(b).length - pathFor(a).length)[0];
  const id = currentModule ? path.slice(pathFor(currentModule).length + 1) : "";
  const legacy = !s.grants.some(
    (g) => g.recordIds.includes("coastal-register") || g.recordIds.includes("exchange-register"),
  );
  const items = (
    <nav aria-label="Authority navigation">
      {groups.map(([group, keys], i) => {
        const allowed = keys.filter((k) => nav.includes(k));
        return !allowed.length && i !== 0 ? null : (
          <div className="au-group" key={group}>
            <small>{group}</small>
            {i === 0 && (
              <Link
                href="/authority"
                aria-current={path === "/authority" ? "page" : undefined}
                onClick={() => open(false)}
              >
                <LayoutDashboard />
                Overview
              </Link>
            )}
            {allowed.map((k) => {
              const Icon = icons[k];
              return (
                <Link
                  key={k}
                  aria-current={currentModule === k ? "page" : undefined}
                  href={pathFor(k)}
                  onClick={() => open(false)}
                >
                  <Icon />
                  {modules[k][0]}
                </Link>
              );
            })}
          </div>
        );
      })}
    </nav>
  );
  const data =
    read.data && scenario === "Empty"
      ? { ...read.data, rows: [], history: [], totalReports: null, daily: {} }
      : read.data && scenario === "Partial"
        ? {
            ...read.data,
            rows: read.data.rows.slice(0, 12),
            daily: {},
            totalReports: null,
            history: [],
          }
        : read.data;
  const blocked = scenario === "Restricted" || scenario === "Network failure" || read.isError;
  function perform(command: Command) {
    if (store.getState().session !== s || scenario !== "Normal")
      throw Error(
        scenario === "Conflict"
          ? "Version conflict. Refresh before resubmitting."
          : "Updates unavailable. Check your session and data status.",
      );
    const dest = authorityService.execute(s, command);
    void client.cancelQueries({ queryKey: key });
    client.setQueryData(key, authorityService.read(s));
    notify(command.action + " recorded · simulation");
    if (command.id === "new") router.push(pathFor(command.kind, dest));
  }
  const alerts = data?.rows.filter((r) => overdue(r) || r.priority === "Urgent") ?? [];
  const searchResults = (rows: Item[]) =>
    rows.filter((r) =>
      [r.id, r.title, r.road, r.group].join(" ").toLowerCase().includes(term.trim().toLowerCase()),
    );
  return (
    <div className="au">
      <aside className="au-rail">
        <Link href="/" aria-label="Roadwatch Ghana">
          <Wordmark compact />
        </Link>
        {items}
      </aside>
      <header className="au-header">
        <div className="au-mobile">
          <Panel
            kind="drawer"
            title="Authority navigation"
            description="Available destinations"
            open={drawer}
            onOpenChange={open}
            trigger={
              <IconButton label="Open navigation">
                <Menu />
              </IconButton>
            }
          >
            {items}
          </Panel>
          <Wordmark compact />
        </div>
        <Popout
          label="Organisation"
          trigger={
            <button className="au-office">
              {s.organizationId === "org-coastal" ? "Accra" : "Inland"} · Demo office{" "}
              <ChevronDown size={16} />
            </button>
          }
        >
          <p>{s.organizationId}</p>
          <small>Only assigned jurisdictions are visible.</small>
        </Popout>
        <div className="rw-actions">
          {!legacy && !blocked && data && (
            <>
              <Panel
                open={searchOpen}
                onOpenChange={setSearch}
                title="Search office records"
                description="Search assigned records by reference, road or name."
                trigger={
                  <IconButton label="Search">
                    <Search size={19} />
                  </IconButton>
                }
              >
                <Input
                  aria-label="Office search"
                  value={term}
                  onChange={(e) => search(e.target.value)}
                />
                <div onClick={() => setSearch(false)}>
                  <ShortList rows={searchResults(data.rows)} />
                </div>
              </Panel>
              <Panel
                title="Needs attention"
                open={alertsOpen}
                onOpenChange={setAlertsOpen}
                description="Overdue responsibilities and urgent reviews."
                trigger={
                  <IconButton label={"Notifications, " + alerts.length}>
                    <Bell size={19} />
                  </IconButton>
                }
              >
                <div onClick={() => setAlertsOpen(false)}>
                  <ShortList rows={alerts} />
                </div>
              </Panel>
            </>
          )}
          <Popout
            label="Account details"
            trigger={
              <button
                className="au-avatar"
                aria-label={s.identity.displayName.slice(0, 2).toUpperCase() + " account"}
              >
                {s.identity.displayName.slice(0, 2).toUpperCase()}
              </button>
            }
          >
            <strong>{s.identity.displayName}</strong>
            <p>
              {s.identity.roles.join(", ")} · {s.organizationId}
            </p>
            <Appearance />
            <Link className="rw-link" href="/authority/auth/sign-in">
              Change development identity
            </Link>
            <Button onClick={() => void store.getState().end()}>Sign out</Button>
          </Popout>
        </div>
      </header>
      <main tabIndex={-1} id="main-content">
        {legacy && path === "/authority" ? (
          <>
            <h1>Authority foundation</h1>
            <p>
              Limited test membership. Choose a scoped identity to review operational workflows.
            </p>
            <FoundationProbe />
          </>
        ) : (
          <>
            {currentModule && (
              <nav aria-label="Breadcrumb" className="au-crumb">
                <Link href="/authority">Overview</Link> /{" "}
                <Link href={pathFor(currentModule)}>{modules[currentModule][0]}</Link>
                {id && " / Record"}
              </nav>
            )}
            {message && (
              <p role="status" className="au-message">
                {message} <button onClick={() => notify("")}>Dismiss</button>
              </p>
            )}
            {scenario !== "Normal" && (
              <p role="status">
                {scenario} · Simulated response. Updates paused.{" "}
                <Button
                  variant="outline"
                  onClick={() => {
                    setScenario("Normal");
                    void read.refetch();
                  }}
                >
                  Refresh
                </Button>
              </p>
            )}
            {blocked ? (
              <section>
                <h1>Records unavailable</h1>
                <p>Check membership and connectivity before trying again.</p>
                <Button
                  onClick={() => {
                    setScenario("Normal");
                    void read.refetch();
                  }}
                >
                  Retry
                </Button>
              </section>
            ) : !data ? (
              <p role="status">Loading office records…</p>
            ) : path === "/authority" ? (
              <Overview session={s} nav={nav} data={data} />
            ) : currentModule === "intelligence" || currentModule === "reports" ? (
              id ? (
                <h1>View unavailable</h1>
              ) : (
                <Intelligence
                  key={path + scenario}
                  session={s}
                  data={data}
                  reporting={currentModule === "reports"}
                  scenario={scenario}
                />
              )
            ) : currentModule ? (
              <Register
                key={path}
                module={currentModule}
                id={id}
                session={s}
                data={data}
                perform={perform}
              />
            ) : (
              <h1>Access restricted</h1>
            )}
            <footer>
              <small>Roadwatch Ghana · A Neuvora Product · Simulated office</small>
              <details>
                <summary>Development scenarios</summary>
                <div className="rw-actions">
                  <Select
                    aria-label="Workspace scenario"
                    value={scenario}
                    onChange={(e) => setScenario(e.target.value)}
                  >
                    {[
                      "Normal",
                      "Empty",
                      "Partial",
                      "Stale",
                      "Network failure",
                      "Restricted",
                      "Conflict",
                    ].map((v) => (
                      <option key={v}>{v}</option>
                    ))}
                  </Select>
                  <Link className="rw-link" href="/auth/sign-in">
                    Switch identity
                  </Link>
                  <Button variant="outline" onClick={() => void store.getState().end(true)}>
                    Simulate session expiry
                  </Button>
                </div>
              </details>
            </footer>
          </>
        )}
      </main>
    </div>
  );
}
