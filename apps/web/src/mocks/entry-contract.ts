import { z } from "zod";
export const entryRequest = z.strictObject({
  action: z.enum(["enquiry"]),
  scenario: z.enum(["normal", "error"]),
});
export type EntryRequest = z.infer<typeof entryRequest>;
export const entryResult = z.enum(["accepted"]);
