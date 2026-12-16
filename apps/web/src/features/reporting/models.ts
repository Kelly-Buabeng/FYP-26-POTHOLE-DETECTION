import { z } from "zod";
import { idSchema, timestampSchema } from "@/types/common";
import { locationSchema } from "@/features/geospatial/models";
import { categoryIds } from "./taxonomy";
export const reportSchema = z.object({
  id: idSchema,
  version: z.number().int().positive(),
  reporterId: idSchema,
  categoryId: z.enum(categoryIds),
  subtypeLabel: z.string().nullable(),
  observedAt: timestampSchema,
  acceptedAt: timestampSchema,
  location: locationSchema,
  description: z.string().min(1),
  incidentId: idSchema.nullable(),
  state: z.enum(["accepted", "under-review", "approved", "rejected"]),
  evidenceIds: z.array(idSchema),
});
export type CitizenReport = z.infer<typeof reportSchema>;
export interface Evidence {
  id: string;
  reportId: string;
  kind: "photo" | "voice";
  capturedAt: string | null;
  originalReference: string;
  derivativeReference: string | null;
  privacyState: "pending" | "processed" | "failed";
  synthetic: boolean;
}
