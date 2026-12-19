import { citizenInbox } from "@/features/citizen/service";
import { matches, inPeriod, type Criteria } from "./filters";
import { today, area, office, type Item } from "./domain";
import { distribution } from "./metrics";

// Runs inside the mock service. No owner, report, location or participant key leaves it.
export function participation(records: Item[], c: Criteria) {
  const scope = records.filter((r) => r.org === office && r.zone === area);
  const issues = new Map(scope.filter((r) => r.kind === "incidents").map((r) => [r.id, r]));
  const contributors = new Set<string>(),
    confirmations = new Set<string>(),
    reports: Item[] = [];
  const daily: Record<string, number> = {};
  let feedback = 0,
    linked = 0,
    decided = 0,
    verified = 0;
  const inbox = citizenInbox();
  for (const r of scope) {
    if (r.kind !== "verification") continue;
    let issue = issues.get(r.links[0]);
    if (issue?.mergedInto) issue = issues.get(issue.mergedInto);
    if (!matches(issue ? { ...issue, category: r.category } : r, c)) continue;
    if (inPeriod(c, r.day)) {
      reports.push(r);
      daily[r.day] = (daily[r.day] ?? 0) + 1;
      if (r.owner) contributors.add(r.owner);
      if (issue) linked++;
    }
    if (
      inPeriod(c, r.decided) &&
      ["Approved", "Associated", "Rejected", "Verified"].includes(r.state)
    ) {
      decided++;
      if (r.state !== "Rejected") verified++;
    }
    if (!r.owner || !issue) continue;
    const events =
      inbox.reports
        .find((v) => v.id === r.id)
        ?.updates.filter((u) =>
          inPeriod(c, u.at.slice(0, 10) > today ? today : u.at.slice(0, 10)),
        ) ?? [];
    feedback += events.filter((e) =>
      ["Repair feedback", "Reassessment request"].includes(e.kind),
    ).length;
    if ((inPeriod(c, r.day) && r.confirmation) || events.some((e) => e.kind === "Still present")) {
      confirmations.add(JSON.stringify([issue.id, r.owner]));
      contributors.add(r.owner);
    }
  }
  return {
    total: reports.length,
    linked,
    contributors: contributors.size,
    confirmations: confirmations.size,
    feedback,
    decided,
    verified,
    daily,
    byCategory: distribution(reports, (r) => r.category ?? "Unknown"),
  };
}
