import type { Versioned } from "@/types/common";
// Provisional client records, not a finalized backend schema.
export interface WorkOrder extends Versioned {
  organizationId: string;
  assetId: string | null;
  kind: "preventive" | "corrective" | "emergency";
  state:
    "created" | "assigned" | "executing" | "completion-submitted" | "approved" | "held" | "rework";
}
export interface IncidentWorkLink {
  incidentId: string;
  workOrderId: string;
  coverage: string;
  unresolvedDefects: boolean;
}
export interface Assignment {
  id: string;
  recordId: string;
  userId: string;
  organizationId: string;
  assignedAt: string;
}
export interface RepairVerification {
  id: string;
  workOrderId: string;
  completedBy: string;
  reviewerId: string | null;
  state: "pending" | "approved" | "returned";
  evidenceIds: string[];
}
export function canIndependentlyReview(review: RepairVerification, actorId: string) {
  return (
    review.state === "pending" && review.reviewerId === actorId && review.completedBy !== actorId
  );
}
// Deliberately no automatic incident closure, reopening, scoring or transition engine.
