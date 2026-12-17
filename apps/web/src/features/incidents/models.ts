import { z } from "zod";
import { idSchema, timestampSchema } from "@/types/common";
import { locationSchema } from "@/features/geospatial/models";
import { categoryIds } from "@/features/reporting/taxonomy";
export const primaryStages = [
  "Reported",
  "Under verification",
  "Verified",
  "Routed",
  "Acknowledged",
  "Assessment scheduled",
  "Prioritized",
  "Assigned",
  "Repair scheduled",
  "In progress",
  "Repair completed",
  "Resolution verified",
  "Closed",
] as const;
export const alternativeStates = [
  "Rejected",
  "Duplicate",
  "Expired",
  "Transferred",
  "Awaiting resources",
  "On hold",
  "Escalated",
  "Reopened",
] as const;
export const incidentSchema = z.object({
  id: idSchema,
  version: z.number().int().positive(),
  title: z.string().min(1),
  categoryId: z.enum(categoryIds),
  organizationId: idSchema,
  jurisdictionId: idSchema,
  stage: z.enum([...primaryStages, ...alternativeStates]),
  severity: z.enum(["Minor", "Low", "Moderate", "High", "Critical"]).nullable(),
  priority: z.object({ label: z.string(), reason: z.string() }).nullable(),
  location: locationSchema,
  reportIds: z.array(idSchema),
  assetId: idSchema.nullable(),
  updatedAt: timestampSchema,
  source: z.enum(["synthetic", "service"]),
});
export type Incident = z.infer<typeof incidentSchema>;
