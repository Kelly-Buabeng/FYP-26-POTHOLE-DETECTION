import type { Versioned } from "@/types/common";
export interface Inspection extends Versioned {
  incidentId: string | null;
  assetId: string | null;
  organizationId: string;
  state: "scheduled" | "executing" | "findings-submitted";
  inspectorId: string | null;
  findings: string | null;
}
