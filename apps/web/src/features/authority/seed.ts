import { personas } from "@/mocks/fixtures";
import { places, citizenInbox } from "@/features/citizen/service";
import { today, row, policyFamilies, type Item } from "./domain";
export function sample() {
  const records: Item[] = [];
  for (const [i, p] of places.entries()) {
    const asset = "AST-" + (401 + i);
    records.push(
      row("incidents", p.id, p.title, p.area, p.stage, {
        place: { ...p },
        category: p.category,
        day: p.day,
        road: p.road,
        links: [asset],
        priority: i === 1 ? "Urgent" : undefined,
        due: "2026-12-" + (15 + i),
        verified: true,
        assigned: ["coordinator"],
      }),
      row("assets", asset, p.road + " · " + p.title, p.category, "Reported", {
        place: { ...p },
        road: p.road,
        category: p.category,
        day: "2026-11-01",
        logbook: ["2026-11-01 · Entered Coastal register · prior responsibility unknown"],
        owner: "Responsibility under review",
        note: p.condition ?? "No assessed condition",
        links: [p.id],
      }),
    );
  }
  const roads = [
    "Independence Avenue",
    "Liberation Road",
    "High Street",
    "Oxford Street",
    "Ridge Road",
    "Castle Road",
    "Ring Road West",
  ];
  for (let i = 0; i < 38; i++) {
    const p = places[i % places.length],
      road = roads[i % roads.length],
      seq = i + 218,
      id = "INC-" + seq,
      day = "2026-12-" + String(3 + ((i * 7 + Math.floor(i / 4)) % 16)).padStart(2, "0");
    const level = (["High", "Low", "Moderate", "Minor", "Critical", "Moderate", "High"] as const)[
        i % 7
      ],
      stage = i % 8 === 0 ? "Closed" : i % 3 === 0 ? "Acknowledged" : "Routed";
    records.push(
      row("incidents", id, p.title, p.area, stage, {
        day,
        category: p.category,
        verified: true,
        road,
        place: {
          ...p,
          id,
          road,
          day,
          stage,
          severity: level,
          lat: p.lat + ((i % 9) - 4) * 0.002,
          lng: p.lng + ((i % 11) - 5) * 0.003,
        },
        assigned: stage === "Acknowledged" ? ["coordinator"] : [],
        due: "2026-12-" + (14 + (i % 9)),
        ack: stage !== "Routed" ? day : undefined,
        closed: stage === "Closed" ? "2026-12-18" : undefined,
      }),
    );
    for (let j = 0; j <= i % 3; j++)
      records.push(
        row("verification", "CASE-" + seq + "-" + j, p.title, "Report", "Approved", {
          day,
          category: p.category,
          road,
          links: [id],
          assigned: ["reviewer", "lead"],
          owner: "source-" + seq + "-" + j,
          decisionBy: "reviewer",
          decided: day,
          confirmation: j > 0,
        }),
      );
  }
  for (const [i, title] of [
    "Broken curb",
    "Standing water",
    "Unmarked excavation",
    "Blocked footpath",
    "Possible duplicate",
    "Pothole",
  ].entries()) {
    const p = places[i % places.length];
    records.push(
      row("verification", "REV-" + (301 + i), title, "Report", "Under verification", {
        category: (["RW03", "RW05", "RW18", "RW19", "RW04", "RW01"] as const)[i],
        assigned: i === 5 ? ["reviewer", "lead", "custodian"] : ["reviewer", "lead"],
        evidenceStatus:
          i === 0 ? "Processing failed" : i >= 4 ? "Masking reviewed" : "Privacy hold",
        day: "2026-12-" + (18 - i),
        road: i === 4 ? places[0].road : p.road,
        owner: "witness-" + i,
        proof: "One synthetic photograph · privacy check pending",
        priority: i === 2 ? "Urgent" : "Normal",
      }),
    );
  }
  records.push(
    row("maintenance", "WO-151", "Patch surface on Castle Road", "Corrective", "Scheduled", {
      day: "2026-12-15",
      links: ["castle", "AST-402", "TEAM-1"],
      allocations: { "TEAM-1": 1 },
      assigned: ["crew"],
      due: "2026-12-18",
      originalDue: "2026-12-18",
      road: "Castle Road",
      place: places[1],
      amount: 780,
    }),
    row(
      "maintenance",
      "WO-150",
      "Inspect streetlight housing",
      "Preventive",
      "Awaiting resources",
      { links: ["AST-403"], due: "2026-12-14", place: places[2] },
    ),
    row("maintenance", "WO-149", "Clear gutter outlet", "Emergency", "In progress", {
      links: ["AST-401"],
      place: places[0],
      due: "2026-12-17",
      assigned: ["planner"],
      progress: 40,
      cost: 250,
    }),
    row("inspections", "INS-81", "Check drainage outlet", "Safety", "Scheduled", {
      links: ["incident-drain", "AST-401"],
      assigned: ["surveyor"],
      place: places[0],
      due: "2026-12-19",
    }),
    row("inspections", "INS-80", "Check lane surface", "Condition", "Finding open", {
      links: ["castle", "AST-402"],
      assigned: ["surveyor"],
      place: places[1],
      note: "Edge cracking observed. Check after repair.",
      due: "2026-12-15",
    }),
    ...[
      "Surface team",
      "Drainage team",
      "Kweku · Contractor",
      "Afia · Maintenance",
      "Yaw · Inspector",
      "Roller",
      "Bitumen · kg",
      "Safety cones",
    ].map((title, i) =>
      row(
        "resources",
        "TEAM-" + (i + 1),
        title,
        [
          "Team",
          "Team",
          "Contractor",
          "Personnel",
          "Personnel",
          "Equipment",
          "Material",
          "Equipment",
        ][i],
        i === 1 ? "Unavailable" : "Available",
        {
          quantity: [4, 3, 1, 1, 1, 2, 300, 40][i],
          used: i === 0 ? 1 : 0,
          owner: [undefined, undefined, "crew", "planner", "surveyor"][i],
        },
      ),
    ),
    row("organizations", "ORG-1", "Coastal Infrastructure Office", "Office", "Active", {
      owner: "Synthetic Accra district",
    }),
    ...[
      "Ring Road West · overlap",
      "Station Road · coverage gap",
      "Oxford Street · uncertain owner",
    ].map((title, i) =>
      row("organizations", "JUR-" + i, title, "Jurisdiction", "Review needed", {
        links: ["ORG-1"],
      }),
    ),
    ...["coordinator", "planner", "surveyor", "crew", "reviewer"].map((user, i) =>
      row("users", "USR-" + i, user, ["R03", "R05", "R04", "R06", "R09"][i], "Active", {
        owner: user,
        permissions: Object.values(personas)
          .find((p) => p.identity.id === user)
          ?.grants.map((g) => g.permission),
        links: ["ORG-1"],
      }),
    ),
    ...policyFamilies.map((name, i) =>
      row("policies", "CFG-" + (i + 1), name + " rules", name, "Active", {
        revision: 1,
        live: 1,
        versions: [{ number: 1, rule: "Current demonstration version · no production effect" }],
        note: "Current demonstration version · no production effect",
      }),
    ),
    row("communications", "COM-10", "Drain clearance advisory", "Saved areas", "Draft", {
      proposedBy: "manager",
      note: "Allow extra time near Ring Road West.",
    }),
    ...[
      "Reporting gateway",
      "Offline sync",
      "Pothole model · preview v1",
      "Evidence service",
      "Notifications",
      "Data quality",
      "Integration gateway",
    ].map((title, i) =>
      row(
        "platform",
        "SYS-" + i,
        title,
        ["Service", "Queue", "AI", "Processing", "Delivery", "Validation", "Integration"][i],
        ["Simulated", "Delayed", "Unavailable", "Pending", "Unavailable", "Warning", "Unconnected"][
          i
        ],
        {
          note: [
            "Local acceptance only",
            "No background sync",
            "Human review required",
            "Privacy review outstanding",
            "No external delivery",
            "Unconfirmed asset ownership",
            "No provider configured",
          ][i],
        },
      ),
    ),
    ...[
      "Institutional coordination",
      "Privacy request",
      "Retention",
      "Disclosure",
      "Aggregate publication",
      "Responsibility review",
    ].map((group, i) =>
      row("governance", "GOV-" + i, group + " · Coastal office", group, "Pending review", {
        proposedBy: "manager",
      }),
    ),
  );
  for (const [title, group, state, note] of [
    [
      "Backup and recovery",
      "Continuity",
      "Unconnected",
      "Restore checks and retention are unavailable.",
    ],
    [
      "Application errors",
      "Diagnostics",
      "Review needed",
      "Demo event · report retry interrupted. No production trace collected.",
    ],
    [
      "Capacity monitoring",
      "Performance",
      "Unavailable",
      "No load or throughput measurements connected.",
    ],
    [
      "Evidence processing delay",
      "Technical incident",
      "Investigating",
      "Simulated privacy queue delay. Withhold evidence until cleared.",
    ],
    ["Location routing", "Integration", "Unconnected", "Manual responsibility review required."],
  ]) {
    records.push(row("platform", "SYS-" + records.length, title, group, state, { note }));
  }
  records.push(
    row("incidents", "INC-290", "Debris after a spill", "Osu", "Acknowledged", {
      category: "RW20",
      road: "Oxford Street",
      verified: true,
      assigned: ["coordinator"],
      priority: "Urgent",
      safety: "Check traffic impact before reconfirmation",
    }),
  );
  for (const [i, p] of places.entries()) {
    const asset = "AST-" + (401 + i);
    const links = [asset],
      day = "2026-12-0" + (1 + (i % 5)),
      due = "2026-12-" + (10 + (i % 5));
    records.push(
      row(
        "maintenance",
        "PRIOR-" + i,
        "Earlier repair · " + p.road,
        i % 2 ? "Corrective" : "Preventive",
        "Verified",
        {
          day,
          links,
          place: p,
          assigned: ["crew"],
          originalDue: due,
          due,
          started: day,
          actualFinish: i % 2 ? due : "2026-12-15",
          closed: "2026-12-16",
          amount: 320 + i * 15,
          cost: i === 0 ? undefined : 300 + i * 20,
          completedBy: "crew",
          approvedBy: "supervisor",
          beforeProof: "Site A · " + day,
          afterProof: "Completion B · " + due,
        },
      ),
      row("inspections", "VISIT-" + i, "Initial visit · " + p.road, "Condition", "Completed", {
        day,
        due: day,
        closed: day,
        links,
        place: p,
        finding: "Surface observation",
        assigned: ["surveyor"],
      }),
    );
  }
  for (const r of records) {
    if (r.kind === "incidents") {
      r.desk =
        r.id.startsWith("INC-") && Number(r.id.slice(4)) % 3 === 1
          ? "Harbour office"
          : "Coastal office";
      r.resolved = r.closed;
      if (r.place && r.id.startsWith("INC-")) {
        const index = places.findIndex((p) => p.road === r.place!.road);
        if (index >= 0) r.links.push("AST-" + (401 + index));
      }
    }
    if (r.cost != null) r.spentOn = r.closed ?? r.day;
    if (r.kind === "inspections") r.originalDue = r.due;
    if (r.place) r.category ??= r.place.category;
  }
  return records;
}
export function intake(rows: Item[]) {
  for (const report of citizenInbox().reports) {
    let r = rows.find((v) => v.id === report.id);
    if (!r) {
      const o = report.observation;
      r = row(
        "verification",
        report.id,
        report.reference + " · " + (o.subtype || o.category),
        "Citizen report",
        report.status,
        {
          road: o.road,
          day: report.submitted.slice(0, 10) > today ? today : report.submitted.slice(0, 10),
          confirmation: o.decision === "confirm",
          owner: report.owner,
          category: o.category,
          assigned: ["reviewer", "lead"],
          links: report.incidentId ? [report.incidentId] : [],
          proof: o.media.length + " files declared · unprocessed",
          source: report.reference,
          original:
            o.category +
            " · " +
            o.road +
            " · " +
            o.observed +
            " · " +
            o.source +
            " · " +
            o.media.length +
            " attachment(s)",
          decisionBy: report.status === "Rejected" ? "reviewer" : undefined,
        },
      );
      rows.unshift(r);
    }
    const appeal = report.updates.find((u) => u.kind === "Moderation appeal");
    if (appeal && r.appeal !== appeal.at) {
      r.appeal = appeal.at;
      r.state = "Appealed";
      r.version++;
    }
  }
}
