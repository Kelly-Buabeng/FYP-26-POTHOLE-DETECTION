import { createApiClient } from "@/services/api-client";
import { mockApiPath, mockMode } from "@/config/environment";
import { type EntryRequest, entryResult } from "./entry-contract";
// Send only fixture selectors. No email, credentials, codes or message content leave the form.
export function simulate(action: EntryRequest["action"], scenario: EntryRequest["scenario"]) {
  if (!mockMode) throw new Error("Preview disabled");
  return createApiClient({ baseUrl: window.location.origin + mockApiPath }).request(
    "/entry",
    entryResult,
    {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ action, scenario }),
    },
  );
}
