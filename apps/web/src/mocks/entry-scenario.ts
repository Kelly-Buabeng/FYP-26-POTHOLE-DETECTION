import type { Step } from "@/features/authentication/entry-page";
import type { Values } from "@/features/authentication/entry-fields";
import type { EntryRequest } from "./entry-contract";

export function scenarioFor(
  step: Step,
  { email, password, code }: Values,
): EntryRequest["scenario"] {
  if (email === "error@example.test" || code === "999999") return "error";
  if (code === "000000") return "expired";
  if (code && code !== "246810") return "invalid";
  if (step === "institution" || step === "sign-in") {
    if (password !== "preview-road" || email === "invalid@example.test") return "invalid";
    if (email === "suspended@example.test" || email === "restricted@example.test")
      return "restricted";
    if (email === "pending@example.test") return "pending";
    if (step === "institution") {
      if (email === "multi@example.test") return "multi";
      if (email === "unassigned@example.test") return "unassigned";
      if (email !== "officer@example.test") return "invalid";
    } else if (email === "officer@example.test" || email === "multi@example.test") return "invalid";
  }
  return "normal";
}
