import type { PermissionId, RoleId } from "./permission-catalogue";
export interface Identity {
  id: string;
  displayName: string;
  status: "active" | "restricted";
  roles: RoleId[];
}
export interface Organization {
  id: string;
  name: string;
  synthetic: boolean;
}
export interface Membership {
  organizationId: string;
  active: boolean;
  role: RoleId;
}
export interface Grant {
  permission: PermissionId;
  role: RoleId;
  organizationId: string | null;
  jurisdictionIds: string[];
  recordIds: string[];
  fields: string[];
  validUntil: string;
}
export interface MockSession {
  identity: Identity;
  audience: "citizen" | "authority";
  organizationId: string | null;
  memberships: Membership[];
  grants: Grant[];
  invitationComplete: boolean;
  mfaComplete: boolean;
  expiresAt: string;
  revision: number;
}
