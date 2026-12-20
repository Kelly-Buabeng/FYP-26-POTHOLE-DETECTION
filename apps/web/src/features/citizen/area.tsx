"use client";
import {
  createContext,
  useContext,
  useMemo,
  useState,
  useSyncExternalStore,
  type ReactNode,
} from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useStore } from "zustand";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, Home, Map as MapIcon, Plus, Files, UserRound } from "lucide-react";
import { useFoundation } from "@/components/providers";
import { Wordmark } from "@/components/brand";
import { NavItem } from "@/components/patterns/layout";
import { Notice } from "@/components/ui/feedback";
import { Button, Select } from "@/components/ui/controls";
import { scopeKey } from "@/services/query-client";
import { mockScenarios, type MockScenario } from "@/services/contracts";
import { createDraftRepository, type LocalDraft } from "@/lib/persistence/drafts";
import type { MockSession } from "@/features/authentication/models";
import type { PermissionId } from "@/features/authentication/permission-catalogue";
import { citizenService, type Snapshot } from "./service";
import { FoundationProbe } from "@/components/foundation-probe";
import "./citizen.css";
const routes = [
  ["Overview", "", Home],
  ["Explore", "/explore", MapIcon],
  ["Report", "/report", Plus],
  ["My reports", "/reports", Files],
  ["Account", "/account", UserRound],
] as const;
function connectivity(fn: () => void) {
  window.addEventListener("online", fn);
  window.addEventListener("offline", fn);
  return () => {
    window.removeEventListener("online", fn);
    window.removeEventListener("offline", fn);
  };
}
function useWorkspace(session: MockSession) {
  const { store } = useFoundation();
  const [scenario, setScenario] = useState<MockScenario>("normal");
  const [disconnected, toggle] = useState(false);
  const network = useSyncExternalStore(
    connectivity,
    () => navigator.onLine,
    () => true,
  );
  const queryClient = useQueryClient();
  const service = useMemo(() => citizenService(session), [session]);
  const key = [...scopeKey(session), "citizen"];
  const scope = { ownerId: session.identity.id, organizationId: null };
  const read = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => service.read(signal),
    networkMode: "always",
    retry: false,
  });
  const drafts = useQuery({
    queryKey: [...key, "local"],
    networkMode: "always",
    queryFn: async () => {
      const db = createDraftRepository();
      try {
        return await db.list(scope);
      } finally {
        db.close();
      }
    },
  });
  const [error, setError] = useState("");
  async function refresh() {
    await queryClient.invalidateQueries({ queryKey: key });
  }
  const current = () => store.getState().session?.revision === session.revision;
  function write(fn: () => void) {
    if (
      !current() ||
      scenario === "restricted" ||
      scenario === "error" ||
      scenario === "conflict" ||
      disconnected ||
      !network
    ) {
      setError("Change not saved. Check access and connection, refresh the record and try again.");
      return false;
    }
    try {
      fn();
      setError("");
      void queryClient.cancelQueries({ queryKey: key, exact: true });
      queryClient.setQueryData(key, service.snapshot());
      return true;
    } catch {
      setError("This change is unavailable for this account.");
      return false;
    }
  }
  function change(permission: PermissionId, fn: (d: Snapshot) => void) {
    return write(() => service.change(permission, fn));
  }
  async function local(draft: LocalDraft, remove = false) {
    if (!current()) return false;
    const db = createDraftRepository();
    try {
      const ok = remove ? await db.remove(scope, draft.id) : (await db.save(scope, draft)).ok;
      if (!ok)
        setError(
          "Could not update local storage. Keep this page open and check storage permissions.",
        );
      await refresh();
      return ok;
    } finally {
      db.close();
    }
  }
  const snapshot = read.data;
  const items = drafts.data?.ok
    ? drafts.data.value
        .filter((d) => d.sync.state !== "accepted")
        .sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))
    : [];
  return {
    session,
    scope,
    service,
    scenario,
    setScenario,
    disconnected,
    toggle,
    offline: !network || disconnected,
    read,
    items,
    local,
    current,
    storage: drafts.data?.ok,
    error,
    setError,
    write,
    change,
    refresh,
    data: snapshot && scenario === "empty" ? { ...snapshot, reports: [], alerts: [] } : snapshot,
  };
}
type Model = ReturnType<typeof useWorkspace>;
const Context = createContext<(Model & { data: Snapshot }) | null>(null);
export function useCitizen() {
  const c = useContext(Context);
  if (!c) throw Error("Citizen workspace required");
  return c;
}
export function CitizenArea({ children }: { children: ReactNode }) {
  const { store } = useFoundation();
  const session = useStore(store, (s) => s.session);
  return session ? (
    <Workspace session={session} key={session.revision}>
      {children}
    </Workspace>
  ) : null;
}
function Workspace({ session, children }: { session: MockSession; children: ReactNode }) {
  const state = useWorkspace(session);
  const [tools, setTools] = useState(false);
  const path = usePathname();
  const { data, read, offline, scenario } = state;
  const unread = data?.alerts.filter((a) => !a.readAt).length ?? 0;
  const reporting = path === "/citizen/report";
  return (
    <div className="cw" data-large={data?.prefs.large} data-reduce={data?.prefs.reduce}>
      <header className="cw-head rw-between">
        <Link href="/" aria-label="Roadwatch Ghana">
          <Wordmark />
        </Link>
        <nav aria-label="Citizen navigation" className="cw-nav">
          {routes.map(([label, suffix, Icon]) => (
            <NavItem
              key={label}
              current={
                path === "/citizen" + suffix ||
                (!!suffix && path.startsWith("/citizen" + suffix + "/"))
              }
              href={"/citizen" + suffix}
            >
              <Icon size={18} aria-hidden />
              {label}
            </NavItem>
          ))}
        </nav>
        <div className="rw-actions">
          <Link
            className="cw-bell"
            aria-label={"Notifications, " + unread + " unread"}
            href="/citizen/notifications"
          >
            <Bell size={19} aria-hidden />
            {!!unread && <b>{unread}</b>}
          </Link>
          <Link
            className="cw-avatar"
            href="/citizen/account"
            aria-label={"Open profile " + (data?.prefs.name.slice(0, 2).toUpperCase() ?? "…")}
          >
            {data?.prefs.name.slice(0, 2).toUpperCase() ?? "…"}
          </Link>
        </div>
      </header>
      <main id="main-content" tabIndex={-1}>
        {offline && (
          <Notice state="offline">
            Local drafts remain on this device. Reconnect and retry queued reports here.
          </Notice>
        )}
        {scenario === "partial" || scenario === "stale" ? (
          <Notice state={scenario}>
            Updates may be missing. Last fixture update 16 Dec 2026, 09:00 GMT.
          </Notice>
        ) : null}
        {state.storage === false && (
          <Notice state="error">
            Device storage unavailable. Drafts and offline submissions cannot be saved.
          </Notice>
        )}
        {state.error && (
          <Notice
            state="error"
            retry={() => {
              state.setError("");
              void state.refresh();
            }}
          >
            {state.error}
          </Notice>
        )}
        {!data ? (
          read.isError ? (
            <Notice state="error" retry={() => void read.refetch()}>
              Unable to load your account.
            </Notice>
          ) : (
            <Notice state="loading" />
          )
        ) : scenario === "restricted" || (scenario === "error" && !reporting) ? (
          <Notice
            state={scenario === "restricted" ? "restricted" : "error"}
            retry={() => state.setScenario("normal")}
          >
            Workspace unavailable. No changes applied.
          </Notice>
        ) : (
          <Context.Provider value={{ ...state, data }}>{children}</Context.Provider>
        )}
      </main>
      <footer>
        <div className="rw-between">
          <small>A Neuvora Product</small>
          <small>Simulation · Fictional records · No live reporting</small>
        </div>
        <details onToggle={(event) => setTools(event.currentTarget.open)}>
          <summary>Development scenarios</summary>
          <div className="rw-actions">
            <label>
              Service scenario
              <Select
                value={scenario}
                onChange={(e) => state.setScenario(e.target.value as MockScenario)}
              >
                {mockScenarios.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </Select>
            </label>
            <Button variant="outline" onClick={() => state.toggle(!state.disconnected)}>
              {state.disconnected ? "Reconnect" : "Simulate offline"}
            </Button>
          </div>
          {tools && <FoundationProbe />}
        </details>
      </footer>
    </div>
  );
}
