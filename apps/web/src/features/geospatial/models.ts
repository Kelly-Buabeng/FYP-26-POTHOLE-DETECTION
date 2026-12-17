import { z } from "zod";
export const locationSchema = z.object({
  latitude: z.number().min(-90).max(90),
  longitude: z.number().min(-180).max(180),
  accuracyMetres: z.number().nonnegative().nullable(),
  source: z.enum(["gps", "manual", "derived"]),
});
export type Location = z.infer<typeof locationSchema>;
export interface Jurisdiction {
  id: string;
  label: string;
  boundaryStatus: "synthetic" | "unverified" | "verified";
}
export interface Responsibility {
  organizationId: string;
  jurisdictionId: string;
  validFrom: string;
  validUntil: string | null;
  source: "synthetic" | "service";
}
