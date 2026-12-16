import type { CategoryId } from "./taxonomy";
// Batch 01 examples, with no invented subtype identifiers.
export const catalogue: Record<CategoryId, { group: string; types: string[] }> = {
  RW01: {
    group: "Group A — Structural infrastructure",
    types: [
      "Potholes",
      "Cracks",
      "Rutting",
      "Depressions",
      "Uneven pavement",
      "Loose aggregates",
      "Failed patches",
      "Damaged slabs",
      "Slippery pavement",
    ],
  },
  RW02: {
    group: "Group A — Structural infrastructure",
    types: [
      "Ruts",
      "Corrugation",
      "Excessive dust",
      "Loose gravel",
      "Mud",
      "Washouts",
      "Erosion",
      "Exposed rocks",
      "Impassable roads",
    ],
  },
  RW03: {
    group: "Group A — Structural infrastructure",
    types: [
      "Collapsed road edges",
      "Erosion",
      "Edge drop-offs",
      "Damaged kerbs",
      "Unstable shoulders",
    ],
  },
  RW04: {
    group: "Group A — Structural infrastructure",
    types: [
      "Blocked gutters",
      "Collapsed drains",
      "Culvert defects",
      "Silt accumulation",
      "Missing drain or manhole covers",
      "Catch basin defects",
      "Drainage overflow",
    ],
  },
  RW05: {
    group: "Group A — Structural infrastructure",
    types: [
      "Flooded roads",
      "Standing water",
      "Submerged road sections",
      "Pipe leaks affecting roads",
      "Recurring water accumulation",
    ],
  },
  RW06: {
    group: "Group A — Structural infrastructure",
    types: [
      "Visible cracks",
      "Bridge deck defects",
      "Damaged railings",
      "Expansion joint defects",
      "Exposed reinforcement",
      "Retaining wall defects",
      "Suspected structural instability",
    ],
  },
  RW07: {
    group: "Group B — Road safety infrastructure",
    types: [
      "Complete signal outage",
      "Stuck signals",
      "Conflicting signals",
      "Abnormal flashing",
      "Damaged signal poles",
      "Pedestrian signal faults",
      "Signal timing concerns",
    ],
  },
  RW08: {
    group: "Group B — Road safety infrastructure",
    types: ["Missing signs", "Damaged signs", "Faded signs", "Obscured signs", "Misleading signs"],
  },
  RW09: {
    group: "Group B — Road safety infrastructure",
    types: [
      "Lane marking defects",
      "Pedestrian crossing markings",
      "Stop line defects",
      "Directional arrow defects",
      "Road stud defects",
      "School-zone marking defects",
    ],
  },
  RW10: {
    group: "Group B — Road safety infrastructure",
    types: [
      "Streetlight outages",
      "Flickering lights",
      "Damaged lighting poles",
      "Exposed electrical cables",
      "Damaged electrical cabinets",
      "Inadequate lighting",
    ],
  },
  RW11: {
    group: "Group B — Road safety infrastructure",
    types: [
      "Damaged speed bumps",
      "Unmarked speed bumps",
      "Excessive speed bump dimensions",
      "Suspected unauthorized speed bumps",
      "Rumble strip defects",
    ],
  },
  RW12: {
    group: "Group B — Road safety infrastructure",
    types: [
      "Guardrail defects",
      "Median barrier defects",
      "Damaged bollards",
      "Crash cushion defects",
      "Reflector defects",
      "Roadside fencing defects",
    ],
  },
  RW13: {
    group: "Group C — Accessibility and mobility",
    types: [
      "Damaged sidewalks",
      "Footbridge defects",
      "Unsafe pedestrian crossings",
      "Refuge island defects",
      "School pedestrian facility defects",
    ],
  },
  RW14: {
    group: "Group C — Accessibility and mobility",
    types: [
      "Ramp defects",
      "Tactile paving defects",
      "Inaccessible pedestrian routes",
      "Accessible signal defects",
    ],
  },
  RW15: {
    group: "Group C — Accessibility and mobility",
    types: [
      "Bus stop defects",
      "Shelter defects",
      "Bus bay defects",
      "Lay-by defects",
      "Cycle lane defects",
    ],
  },
  RW16: {
    group: "Group D — Environmental and operational hazards",
    types: [
      "Fallen trees",
      "Fallen poles",
      "Obstructing cargo",
      "Rocks",
      "Debris",
      "Waste",
      "Obstructing vegetation",
    ],
  },
  RW17: {
    group: "Group D — Environmental and operational hazards",
    types: ["Landslides", "Sinkholes", "Subsidence", "Rockfalls", "Erosion", "Storm damage"],
  },
  RW18: {
    group: "Group D — Environmental and operational hazards",
    types: [
      "Unsafe excavations",
      "Incomplete roadworks",
      "Inadequate construction warnings",
      "Unsafe diversions",
      "Defective repairs",
      "Utility trench defects",
    ],
  },
  RW19: {
    group: "Group D — Environmental and operational hazards",
    types: [
      "Suspected unauthorized structures",
      "Occupied traffic lanes",
      "Blocked footpaths",
      "Obstructions affecting road visibility",
    ],
  },
  RW20: {
    group: "Group E — Temporary and exceptional issues",
    types: [
      "Vehicle breakdowns",
      "Traffic accidents",
      "Vehicle or roadside fires",
      "Spills",
      "Animals obstructing roads",
      "Temporary traffic blockages",
    ],
  },
  RW21: {
    group: "Group E — Temporary and exceptional issues",
    types: [
      "Dangerous bends",
      "Poor junction visibility",
      "Recurring accidents",
      "Unsafe merging arrangements",
      "Recurring bottlenecks",
    ],
  },
  RW22: {
    group: "Group E — Temporary and exceptional issues",
    types: ["Genuinely unlisted infrastructure defects"],
  },
};
