import type { Versioned, Availability } from "@/types/common";
export interface InfrastructureAsset extends Versioned {
  organizationId: string;
  jurisdictionId: string;
  name: string;
  condition: Availability<string>;
}
