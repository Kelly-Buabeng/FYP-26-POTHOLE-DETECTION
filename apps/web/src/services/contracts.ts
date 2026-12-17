import { z } from "zod";
import { timestampSchema } from "@/types/common";
export const responseMetaSchema = z.object({
  correlationId: z.string().min(1),
  asOf: timestampSchema,
  quality: z.enum(["complete", "partial", "stale"]),
  source: z.enum(["synthetic", "service"]),
});
export const pageInfoSchema = z.object({
  nextCursor: z.string().nullable(),
  total: z.number().int().nonnegative().nullable(),
});
export interface ListRequest {
  cursor?: string;
  limit?: number;
  categoryId?: string;
  sort?: "updatedAt:desc" | "updatedAt:asc";
}
export type MockScenario =
  "normal" | "empty" | "restricted" | "partial" | "stale" | "error" | "conflict";
export const mockScenarios: readonly MockScenario[] = [
  "normal",
  "empty",
  "restricted",
  "partial",
  "stale",
  "error",
  "conflict",
];
