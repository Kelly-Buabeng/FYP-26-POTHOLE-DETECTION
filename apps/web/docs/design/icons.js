// Original review sketches. Array order follows RW01–RW22.
const categories = [
  ["Surface defects", "M7 3 3 21M17 3l4 18M13 3l-3 6 4 3-5 8M11 16l4 2"],
  ["Gravel roads", "M7 3 2 21M17 3l5 18M11 6h2M9 10h1m3 1h2m-7 5h3m3-1h1m-4 5h4"],
  ["Road edges", "M4 21 8 3M13 3l1 6-3 2 5 2-2 4 1 4M18 6l2 4m-1 6 2 4"],
  ["Drainage", "M3 5h18v14H3zM7 9v6m5-6v6m5-6v6"],
  ["Flooding", "M12 2q-7 9 0 10 7-1 0-10ZM2 15q3-3 6 0t6 0 7 0M2 20q3-3 6 0t6 0 7 0"],
  ["Bridges", "M2 13h20M5 20V4m14 16V4M2 8Q5 6 5 5q7 11 14 0l3 3M9 10v3m6-3v3"],
  [
    "Traffic signals",
    "M7 2h10v17H7zM12 19v3M3 5l4 3m-4 2 4 3m10-5 4-3m-4 8 4-3M12 6h.1m-.1 4h.1m-.1 5h.1",
  ],
  ["Signs", "M12 2v2m0 5v3m0 5v5M4 4h14l3 2.5L18 9H4zM20 12H6l-3 2.5L6 17h14z"],
  ["Road markings", "M7 3 2 21M17 3l5 18M12 21v-5m0-4V4m-3 4 3-4 3 4"],
  ["Lighting", "M6 21V7q0-4 5-4h4M3 21h6m3-14 3-4h3l3 4zM16 11v4m-4-5-2 2m10-2 2 2"],
  ["Speed control", "M2 16h4q6-12 12 0h4M3 20h18M12 7V3M7 9 4 6m13 3 3-3"],
  ["Barriers", "M2 7h20v8H2zM5 15v6m14-6v6M8 7l-4 8m10-8-4 8m10-8-4 8"],
  ["Pedestrians", "M12 4a1.6 1.6 0 1 0 .1 0M5 12l4-4h4l3 4h4M11 9l-1 5-4 6m4-6 5 2 2 5"],
  ["Accessibility", "M10 3a1.5 1.5 0 1 0 .1 0M10 8l1 6h6l3 5 2-1M10 9h6M7 10a6 6 0 1 0 7 8"],
  [
    "Transit & cycling",
    "M5 18V6q0-3 3-3h8q3 0 3 3v12H5zm0-6h14M5 7h14M8 15h.2m7.6 0h.2M7 18v3m10-3v3",
  ],
  ["Obstructions", "M3 19 14 8m-6 6V7m3 4 7 1m-5-4q-2-7 5-5 7 4 0 9M3 22h18"],
  ["Ground hazards", "M2 18 9 5l7 13zm12-12 3-3 4 3-2 4zM18 15l2-2 2 3-3 2zM2 21h20"],
  ["Roadworks", "M3 20h18M6 20l5-17h2l5 17M9 10h6M8 15h8"],
  ["Encroachment", "M3 21V3m5 18V10l7-6 7 6m-2-1v12H8m5 0v-6h3v6M3 12h5"],
  ["Temporary incidents", "M12 3 1.8 21h20.4zM12 9v5m0 3v.2"],
  ["Road design", "M3 20v-4q0-5 6-5h6q5 0 5-6V3M9 21v-2q0-3 4-3h2q7 0 7-4M3 7h7m-3-3 3 3-3 3"],
  ["Unclassified", "M12 2a10 10 0 1 0 .1 0M9 9a3 3 0 1 1 4 3l-1 1m0 4v.1"],
];

const strokes = {
  menu: "M3 7h18M3 16h18",
  camera: "M3 7h4l2-3h6l2 3h4v13H3zM12 10a3.5 3.5 0 1 0 .1 0",
  locate: "M12 5a7 7 0 1 0 .1 0M12 2v5m0 10v5M2 12h5m10 0h5M12 12h.1",
  pin: "M12 22S4 15 4 10a8 8 0 0 1 16 0q0 5-8 12M12 7a3 3 0 1 0 .1 0",
  arrow: "M5 19 19 5M6 5h13v13",
  tools: "M14 4a6 6 0 0 0-4 8l-7 7 2 2 7-7a6 6 0 0 0 8-5l-4 2-4-4z",
  inbox: "M2 14 6 4h12l4 10v6H2zM2 14h6l2 3h4l2-3h6",
  right: "M4 12h16m-6-6 6 6-6 6",
  next: "M9 6l6 6-6 6",
  down: "M6 9l6 6 6-6",
  back: "M20 12H4m6-6-6 6 6 6",
  home: "M3 10l9-7 9 7v11h-7v-7h-4v7H3z",
  map: "M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zM9 3v16m6-14v16",
  plus: "M4 12h16M12 4v16",
  report: "M5 3h10l4 4v14H5zM9 10h6m-6 5h6",
  person: "M12 3a4 4 0 1 0 .1 0M4 21a8 7 0 0 1 16 0",
  bell: "M3 17q3-2 3-7a6 6 0 0 1 12 0q0 5 3 7zM10 20q2 3 4 0",
  search: "M10 3a7 7 0 1 0 .1 0M15 15l6 6",
  check: "M4 12l5 5L20 6",
  grid: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  chart: "M4 4v16h17M9 15V9m5 6V5m5 10v-4",
  shield: "M12 22Q3 18 4 6l8-4 8 4q1 12-8 16M8 12l3 3 5-6",
  calendar: "M3 6h18v15H3zM7 3v5m10-5v5M3 11h18",
  filters: "M3 8h5m4 0h9M8 6h4v4H8zm-5 10h10m4 0h4m-8-2h4v4h-4z",
  layers: "M2 8l10-5 10 5-10 5zM3 13l9 5 9-5M3 17l9 5 9-5",
  clock: "M12 3a9 9 0 1 0 .1 0M12 7v5l4 2",
};

globalThis.icon = function icon(key, size = 20) {
  const path = typeof key === "number" ? categories[key - 1][1] : strokes[key];
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${path}"/></svg>`;
};
