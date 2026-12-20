import { simulationTime } from "@/config/environment";
import type { MockSession } from "@/features/authentication/models";
import { evaluateAccess } from "@/features/authentication/access";
import type { PermissionId } from "@/features/authentication/permission-catalogue";
import type { Notification } from "@/features/notifications/models";
import { initial, submission, type Observation } from "@/features/reporting/observation";
import type { CategoryId } from "@/features/reporting/taxonomy";
import type { Incident } from "@/features/incidents/models";
import type { LocalDraft } from "@/lib/persistence/drafts";
import type { MockScenario } from "@/services/contracts";
import { draftSchema } from "@/lib/persistence/drafts";

export type Place = {
  id: string;
  title: string;
  category: CategoryId;
  road: string;
  area: string;
  lat: number;
  lng: number;
  severity: Incident["severity"];
  stage: Incident["stage"];
  maintenance?: string;
  condition?: string;
  day: string;
  accuracy: number | null;
};
export const places: Place[] = [
  {
    id: "incident-drain",
    title: "Blocked gutter",
    category: "RW04",
    road: "Ring Road West",
    area: "Accra Central",
    lat: 5.6037,
    lng: -0.187,
    severity: "Moderate",
    stage: "Acknowledged",
    day: "2026-12-16",
    accuracy: 80,
  },
  {
    id: "castle",
    title: "Pothole",
    category: "RW01",
    road: "Castle Road",
    area: "Osu",
    lat: 5.558,
    lng: -0.184,
    severity: "High",
    stage: "Repair scheduled",
    maintenance: "Surface repair planned for 18 Dec. Allow extra time.",
    condition: "Surface damage in the outer lane",
    day: "2026-12-15",
    accuracy: 30,
  },
  {
    id: "light",
    title: "Streetlight outage",
    category: "RW10",
    road: "Liberation Road",
    area: "Airport",
    lat: 5.598,
    lng: -0.177,
    severity: "Low",
    stage: "Resolution verified",
    maintenance: "Light replaced and independently checked on 9 Dec.",
    day: "2026-12-09",
    accuracy: null,
  },
  {
    id: "drain-east",
    title: "Drain clearance",
    category: "RW04",
    road: "Castle Road",
    area: "Osu",
    lat: 5.559,
    lng: -0.182,
    severity: "Moderate",
    stage: "In progress",
    maintenance: "Drain clearing is underway on Castle Road. Keep clear of crews.",
    day: "2026-12-16",
    accuracy: 45,
  },
  {
    id: "crossing",
    title: "Faded crossing",
    category: "RW09",
    road: "Oxford Street",
    area: "Osu",
    lat: 5.562,
    lng: -0.179,
    severity: "High",
    stage: "Verified",
    condition: "Pedestrian markings worn",
    day: "2026-12-08",
    accuracy: 25,
  },
  {
    id: "edge",
    title: "Collapsed road edge",
    category: "RW03",
    road: "Market Street",
    area: "Accra Central",
    lat: 5.59,
    lng: -0.199,
    severity: "High",
    stage: "Repair completed",
    maintenance: "Crew finished work. Independent check pending.",
    day: "2026-12-12",
    accuracy: 65,
  },
];
export const areas = [...new Set(places.map((p) => p.area))];
export type Update = { kind: string; note: string; at: string; files?: string[] };
export type OwnedReport = {
  id: string;
  owner: string;
  reference: string;
  observation: Observation;
  incidentId: string | null;
  status: string;
  submitted: string;
  updates: Update[];
};
export type AlertItem = Notification & { topic: string; text: string; href: string };
export type Preferences = {
  name: string;
  large: boolean;
  reduce: boolean;
  saveData: boolean;
  location: boolean;
  local: boolean;
  private: boolean;
  topics: string[];
  saved: string[];
  following: string[];
  requests: string[];
};
export const topics = [
  "Report status",
  "Evidence request",
  "Maintenance",
  "Followed incident",
  "Saved area",
  "Announcement",
];
export type Snapshot = { reports: OwnedReport[]; alerts: AlertItem[]; prefs: Preferences };
type Records = Snapshot & { receipts: Map<string, { fingerprint: string; id: string }> };
const bank = new Map<string, Records>();
const confirmations = new Map<string, Set<string>>();
export function countFor(id: string) {
  return confirmations.get(id)?.size ?? 0;
}
function confirm(id: string, owner: string) {
  const ids = confirmations.get(id) ?? new Set<string>();
  ids.add(owner);
  confirmations.set(id, ids);
}
export function permitted(
  session: MockSession,
  permission: PermissionId,
  owner = session.identity.id,
) {
  return (
    session.audience === "citizen" &&
    evaluateAccess({
      session,
      permission,
      target: { id: "workspace", organizationId: null, ownerId: owner },
      now: Date.parse(simulationTime),
      fields: ["workspace"],
      facts: { FIELDS: true, FLOW: true, LOG: true, EXP: true, SENS: true },
    }).allowed
  );
}
export function alertFor(
  data: Snapshot,
  owner: string,
  topic: string,
  text: string,
  href: string,
  at = new Date().toISOString(),
) {
  if (data.prefs.topics.includes(topic))
    data.alerts.unshift({
      recipientId: owner,
      id: crypto.randomUUID(),
      createdAt: at,
      readAt: null,
      messageKey: topic,
      topic,
      text,
      href,
      entityId: href.split("/").at(-1) ?? null,
    });
}
function seed(owner: string): Records {
  const reports = places.slice(0, 3).map((p, i): OwnedReport => {
    const submitted = p.day + "T08:40:00Z";
    const status = ["Acknowledged", "Repair scheduled", "Resolution verified"][i];
    const original = initial(p.category);
    return {
      id: ["report-one", "report-castle", "report-light"][i],
      owner,
      reference: "RW-2026-" + (1281 - i),
      submitted,
      incidentId: p.id,
      status,
      observation: {
        ...original,
        road: p.road,
        region: "Greater Accra",
        subtype: p.title,
        lat: String(p.lat),
        lng: String(p.lng),
        confirmed: true,
        observed: submitted.slice(0, 16),
        description: p.title + " on " + p.road + ".",
        media: ["photo"],
      },
      updates: [
        { kind: "Report received", at: submitted, note: "Submitted for review." },
        {
          kind: status,
          note: p.maintenance ?? "The responsible team acknowledged this issue.",
          at: p.day + "T08:55:00Z",
        },
      ],
    };
  });
  const submitted = "2026-12-05T07:00:00Z";
  reports.push({
    id: "report-review",
    owner,
    reference: "RW-2026-1278",
    submitted,
    status: "Rejected",
    incidentId: null,
    observation: {
      ...initial("RW13"),
      confirmed: true,
      road: "Station Road",
      description: "Damaged footpath",
      observed: submitted.slice(0, 16),
    },
    updates: [
      { kind: "Report received", note: "Submitted for review.", at: submitted },
      {
        kind: "Rejected",
        note: "Location could not be identified. You may request a review.",
        at: "2026-12-06T08:30:00Z",
      },
    ],
  });
  const data: Records = {
    reports,
    alerts: [],
    prefs: {
      name: "Ama",
      large: false,
      reduce: false,
      saveData: false,
      location: true,
      local: true,
      private: true,
      topics: [...topics],
      saved: ["Osu"],
      following: ["castle"],
      requests: [],
    },
    receipts: new Map(),
  };
  for (const [i, href, text] of [
    [5, "account", "Review your privacy and data settings."],
    [4, "explore/incidents/crossing", "Osu · Crossing markings need attention."],
    [3, "explore/incidents/castle", "Castle Road · Repair scheduled."],
    [2, "explore/incidents/drain-east", "Drain clearing is underway in Osu."],
    [1, "reports/report-one", "Can you add a landmark for the blocked gutter?"],
    [0, "reports/report-one", "Ring Road West · Report acknowledged."],
  ] as const)
    alertFor(
      data,
      owner,
      topics[i],
      text,
      "/citizen/" + href,
      "2026-12-16T0" + (9 - i) + ":00:00Z",
    );
  return data;
}
export function suggestions(o: Observation) {
  const road = o.road.trim().toLowerCase();
  return places.filter(
    (p) =>
      p.category === o.category &&
      !["Closed", "Resolution verified"].includes(p.stage) &&
      (!road || p.road.toLowerCase().includes(road) || road.includes(p.road.toLowerCase())),
  );
}
export function citizenService(session: MockSession) {
  const owner = session.identity.id;
  function records() {
    if (
      !permitted(session, "citizen_reports.view") ||
      !permitted(session, "citizen_account.manage") ||
      !permitted(session, "citizen_notifications.manage") ||
      !permitted(session, "citizen_infrastructure.view")
    )
      throw Error("Access restricted");
    if (!bank.has(owner)) bank.set(owner, seed(owner));
    return bank.get(owner)!;
  }
  function snapshot(): Snapshot {
    const { reports, prefs, alerts } = records();
    return structuredClone({
      reports: reports.filter((r) => r.owner === owner),
      alerts: alerts.filter((a) => a.recipientId === owner),
      prefs,
    });
  }
  return {
    snapshot,
    async read(signal: AbortSignal) {
      await new Promise((resolve) => setTimeout(resolve, 80));
      signal.throwIfAborted();
      return snapshot();
    },
    change(permission: PermissionId, fn: (d: Snapshot) => void) {
      if (!permitted(session, permission)) throw Error("Access restricted");
      fn(records());
    },
    update(id: string, permission: PermissionId, update: Update) {
      const data = records(),
        r = data.reports.find((v) => v.id === id && v.owner === owner);
      if (!r || !permitted(session, permission, r.owner)) throw Error("Report unavailable");
      if (update.kind === "Moderation appeal" && r.status !== "Rejected")
        throw Error("Appeal unavailable");
      if (update.kind === "Still present" && !permitted(session, "citizen_confirmations.create"))
        throw Error("Confirmation unavailable");
      r.updates.push(update);
      if (update.kind === "Still present" && r.incidentId) confirm(r.incidentId, owner);
      alertFor(
        data,
        owner,
        "Report status",
        r.reference + " · " + update.kind + " received for review.",
        "/citizen/reports/" + id,
      );
    },
    submit(input: LocalDraft, scenario: MockScenario) {
      const draft = draftSchema.parse(input);
      if (
        draft.ownerId !== owner ||
        draft.organizationId !== null ||
        !permitted(session, "citizen_reports.create", draft.ownerId) ||
        scenario === "restricted"
      )
        throw Error("Access restricted");
      const o = submission.parse(draft.observation);
      if (
        o.category !== draft.categoryId ||
        (o.media.length && !permitted(session, "citizen_evidence.submit"))
      )
        throw Error("Check the evidence and category.");
      const data = records(),
        key = draft.idempotencyKey,
        fingerprint = JSON.stringify(o);
      const receipt = data.receipts.get(key);
      if (receipt && receipt.fingerprint !== fingerprint) return null;
      if (receipt)
        return data.reports.find((r) => r.id === receipt.id && r.owner === owner) ?? null;
      if (scenario === "conflict") return null;
      if (scenario === "error") throw Error("Submission unavailable. Retry with the same request.");
      const linked = o.decision === "confirm" ? suggestions(o).find((p) => p.id === o.match) : null;
      if (
        o.decision === "confirm" &&
        (!linked || !permitted(session, "citizen_confirmations.create"))
      )
        throw Error("Review the suggested incident again.");
      const id = crypto.randomUUID(),
        submitted = new Date().toISOString();
      const r: OwnedReport = {
        id,
        owner,
        reference: "RW-" + id.slice(0, 8).toUpperCase(),
        observation: o,
        submitted,
        status: "Under verification",
        incidentId: linked?.id ?? null,
        updates: [
          {
            at: submitted,
            kind: "Report received",
            note: linked
              ? "Confirmation recorded for review."
              : "Awaiting review and incident association.",
          },
        ],
      };
      if (linked) confirm(linked.id, owner);
      data.reports.unshift(r);
      data.receipts.set(key, { id, fingerprint });
      alertFor(
        data,
        owner,
        "Report status",
        r.reference + " · Report received.",
        "/citizen/reports/" + id,
      );
      return r;
    },
  };
}
// Private simulation bridge. Only sanitized fields leave the scoped authority service.
export function citizenInbox() {
  const id = "citizen-ama";
  if (!bank.has(id)) bank.set(id, seed(id));
  return bank.get(id)!;
}
export function publishOutcome(id: string, status: string, incidentId: string | null) {
  const account = citizenInbox(),
    r = account.reports.find((item) => item.id === id);
  if (!r) return;
  r.incidentId = incidentId;
  r.status = status;
  const at = new Date().toISOString();
  r.updates.push({ at, kind: status, note: "Status updated after review." });
  alertFor(
    account,
    r.owner,
    status === "Information requested" ? "Evidence request" : "Report status",
    r.reference + " · " + status,
    "/citizen/reports/" + id,
    at,
  );
}
