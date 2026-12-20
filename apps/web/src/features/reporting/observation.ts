import { z } from "zod";
import { categoryIds } from "./taxonomy";
import { catalogue } from "./subtypes";
export const observation = z
  .object({
    category: z.enum(categoryIds),
    subtype: z.string(),
    road: z.string(),
    landmark: z.string(),
    region: z.string(),
    district: z.string(),
    lat: z.string(),
    lng: z.string(),
    source: z.enum(["manual", "device", "adjusted"]),
    accuracy: z.number().nonnegative().nullable(),
    confirmed: z.boolean(),
    observed: z.string(),
    description: z.string(),
    recurrence: z.string(),
    traffic: z.string(),
    obstruction: z.string(),
    decision: z.enum(["different", "uncertain", "confirm", "none"]),
    match: z.string(),
    media: z.array(z.enum(["photo", "voice"])),
  })
  .strict();
export type Observation = z.infer<typeof observation>;
export function initial(category: Observation["category"]): Observation {
  return {
    category,
    subtype: "",
    road: "",
    landmark: "",
    region: "",
    district: "",
    lat: "",
    lng: "",
    source: "manual",
    accuracy: null,
    confirmed: false,
    observed: new Date().toISOString().slice(0, 16),
    description: "",
    recurrence: "Unknown",
    traffic: "Unknown",
    obstruction: "",
    decision: "none",
    match: "",
    media: [],
  };
}
export const submission = observation.superRefine((v, c) => {
  const issue = (field: keyof Observation, message: string) =>
    c.addIssue({ code: "custom", message, path: [field] });
  if (v.category === "RW22" && !v.description.trim())
    issue("description", "Describe the unlisted issue for review.");
  if (v.subtype && !catalogue[v.category].types.includes(v.subtype))
    issue("subtype", "Choose a type from this category.");
  if (!v.road.trim() && !v.landmark.trim() && !(v.lat && v.lng))
    issue("road", "Enter a road, a landmark or coordinates.");
  if (v.lat || v.lng || v.source === "device") {
    for (const field of ["lat", "lng"] as const) {
      const limit = field === "lat" ? 90 : 180;
      if (
        !v[field].trim() ||
        !Number.isFinite(Number(v[field])) ||
        Math.abs(Number(v[field])) > limit
      )
        issue(field, "Enter a coordinate between −" + limit + " and " + limit + ".");
    }
  }
  if (!v.confirmed) issue("confirmed", "Check and confirm the location.");
  if (
    !v.observed ||
    !Number.isFinite(Date.parse(v.observed + "Z")) ||
    Date.parse(v.observed + "Z") > Date.now()
  )
    issue("observed", "Enter a valid observation time up to now in Ghana.");
});
