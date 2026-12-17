export interface ModerationCase {
  id: string;
  reportId: string;
  reviewerId: string | null;
  state: "open" | "in-review" | "awaiting-evidence" | "decided";
  decision: "approved" | "rejected" | null;
  auditReferenceId: string | null;
}
