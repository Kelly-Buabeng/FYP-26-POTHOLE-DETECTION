import { z } from "zod";
export const idSchema = z.string().min(1).max(120);
export const timestampSchema = z.iso.datetime({ offset: true });
export type EntityId = z.infer<typeof idSchema>;
export type Timestamp = z.infer<typeof timestampSchema>;
export interface Versioned {
  id: EntityId;
  version: number;
  updatedAt: Timestamp;
}
export interface AuditReference {
  id: EntityId;
  correlationId: string;
  recordedAt: Timestamp;
  source: "simulated" | "service";
}
export type Availability<T> = { state: "known"; value: T } | { state: "unknown"; reason: string };
