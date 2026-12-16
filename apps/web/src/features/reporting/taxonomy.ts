// Stable Batch 01 identifiers; subtype IDs remain unapproved.
export const categoryIds = [
  "RW01",
  "RW02",
  "RW03",
  "RW04",
  "RW05",
  "RW06",
  "RW07",
  "RW08",
  "RW09",
  "RW10",
  "RW11",
  "RW12",
  "RW13",
  "RW14",
  "RW15",
  "RW16",
  "RW17",
  "RW18",
  "RW19",
  "RW20",
  "RW21",
  "RW22",
] as const;
export type CategoryId = (typeof categoryIds)[number];
export const categories = [
  {
    id: "RW01",
    title: "Road surface defects",
  },
  {
    id: "RW02",
    title: "Unpaved and gravel road deterioration",
  },
  {
    id: "RW03",
    title: "Road shoulders and edges",
  },
  {
    id: "RW04",
    title: "Drainage infrastructure",
  },
  {
    id: "RW05",
    title: "Flooding and water-related hazards",
  },
  {
    id: "RW06",
    title: "Bridges and structural assets",
  },
  {
    id: "RW07",
    title: "Traffic signals",
  },
  {
    id: "RW08",
    title: "Road signs and directional information",
  },
  {
    id: "RW09",
    title: "Road markings and delineation",
  },
  {
    id: "RW10",
    title: "Street lighting and electrical infrastructure",
  },
  {
    id: "RW11",
    title: "Speed control infrastructure",
  },
  {
    id: "RW12",
    title: "Roadside safety barriers",
  },
  {
    id: "RW13",
    title: "Pedestrian infrastructure",
  },
  {
    id: "RW14",
    title: "Accessibility infrastructure",
  },
  {
    id: "RW15",
    title: "Public transport and cycling infrastructure",
  },
  {
    id: "RW16",
    title: "Physical road obstructions",
  },
  {
    id: "RW17",
    title: "Geological and environmental hazards",
  },
  {
    id: "RW18",
    title: "Roadworks and construction defects",
  },
  {
    id: "RW19",
    title: "Road encroachment and obstruction of public space",
  },
  {
    id: "RW20",
    title: "Temporary traffic incidents",
  },
  {
    id: "RW21",
    title: "Road design and recurring safety concerns",
  },
  {
    id: "RW22",
    title: "Unclassified infrastructure issues",
  },
] as const;
