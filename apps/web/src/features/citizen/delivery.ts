import type { LocalDraft } from "@/lib/persistence/drafts";
import type { useCitizen } from "./area";
type Workspace = ReturnType<typeof useCitizen>;
// Only an acknowledged mock response yields a receipt. The key survives retry.
export async function deliver(w: Workspace, d: LocalDraft) {
  if (!w.current()) return;
  if (w.offline) {
    if (!w.data.prefs.local) throw Error("Enable offline storage or reconnect before submitting.");
    if (!(await w.local({ ...d, sync: { state: "queued" } })))
      throw Error("Unable to queue. Keep this page open.");
    return;
  }
  try {
    const report = w.service.submit(d, w.scenario);
    if (!report) {
      await w.local({ ...d, sync: { state: "conflict", serverVersion: 1 } });
      throw Error(
        "Conflict. Review the local copy and compare the register before starting a fresh request.",
      );
    }
    if (w.items.some((x) => x.id === d.id)) await w.local(d, true);
    await w.refresh();
    return report;
  } catch (e) {
    if (
      w.scenario !== "conflict" &&
      w.data.prefs.local &&
      !(e instanceof Error && e.message.startsWith("Conflict"))
    )
      await w.local({ ...d, sync: { state: "failed", reason: "No receipt" } });
    throw e;
  }
}
