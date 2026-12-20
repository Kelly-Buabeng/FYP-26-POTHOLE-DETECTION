import type { EntryRequest, entryResult } from "./entry-contract";
import type { z } from "zod";
// In-memory exercise only. Refreshing the tab discards all pending institutional steps.
export function createEntryFlow() {
  // This preview has a single synthetic citizen. No identifying input is retained.
  let citizenState: "existing" | "awaiting" | "verified" = "existing";
  let pending: "invited" | "verification" | "challenge" | "multi" | null = null;
  return ({ action, scenario }: EntryRequest): z.infer<typeof entryResult> => {
    if (action === "cancel") {
      pending = null;
      return "accepted";
    }
    if (action === "institution" || action === "invitation" || action === "institution-recovery")
      pending = null;
    if (scenario === "error") return "invalid";
    if (scenario === "expired" || scenario === "restricted" || scenario === "unassigned") {
      pending = null;
      return scenario;
    }
    if (scenario === "invalid") return "invalid";
    switch (action) {
      case "register":
        citizenState = "awaiting";
        return "accepted";
      case "verify-email":
        citizenState = "verified";
        return "accepted";
      case "sign-in":
        if (scenario === "pending" && citizenState === "existing") citizenState = "awaiting";
        return citizenState === "awaiting" ? "pending" : "citizen";
      case "invitation":
        pending = "invited";
        return "accepted";
      case "activate":
        if (pending !== "invited") return "expired";
        pending = "verification";
        return "accepted";
      case "institution":
        if (scenario === "multi") {
          pending = "multi";
          return "challenge";
        }
        pending = scenario === "pending" ? "verification" : "challenge";
        return scenario === "pending" ? "pending" : "challenge";
      case "verify":
        if (pending !== "verification") return "expired";
        pending = "challenge";
        return "challenge";
      case "mfa":
        if (pending === "multi") {
          pending = null;
          return "multi";
        }
        if (pending !== "challenge") return "expired";
        pending = null;
        return "officer";
      default:
        return "accepted";
    }
  };
}
