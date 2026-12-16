import { z } from "zod";
export const entryRequest = z.strictObject({
  action: z.enum([
    "sign-in",
    "register",
    "verify-email",
    "recovery",
    "reset",
    "institution",
    "invitation",
    "activate",
    "verify",
    "mfa",
    "institution-recovery",
    "institution-reset",
    "enquiry",
    "resend",
    "cancel",
  ]),
  scenario: z.enum([
    "normal",
    "invalid",
    "expired",
    "restricted",
    "multi",
    "pending",
    "unassigned",
    "error",
  ]),
});
export type EntryRequest = z.infer<typeof entryRequest>;
export const entryResult = z.enum([
  "accepted",
  "invalid",
  "expired",
  "restricted",
  "pending",
  "unassigned",
  "challenge",
  "citizen",
  "officer",
  "multi",
]);
