import type { CategoryId } from "./taxonomy";
// Approved Roadwatch Ghana drawings, in taxonomy order.
export const categoryPaths = {
  RW01: "M7 3 3 21M17 3l4 18M13 3l-3 6 4 3-5 8M11 16l4 2",
  RW02: "M7 3 2 21M17 3l5 18M11 6h2M9 10h1m3 1h2m-7 5h3m3-1h1m-4 5h4",
  RW03: "M4 21 8 3M13 3l1 6-3 2 5 2-2 4 1 4M18 6l2 4m-1 6 2 4",
  RW04: "M3 5h18v14H3zM7 9v6m5-6v6m5-6v6",
  RW05: "M12 2q-7 9 0 10 7-1 0-10ZM2 15q3-3 6 0t6 0 7 0M2 20q3-3 6 0t6 0 7 0",
  RW06: "M2 13h20M5 20V4m14 16V4M2 8Q5 6 5 5q7 11 14 0l3 3M9 10v3m6-3v3",
  RW07: "M7 2h10v17H7zM12 19v3M3 5l4 3m-4 2 4 3m10-5 4-3m-4 8 4-3M12 6h.1m-.1 4h.1m-.1 5h.1",
  RW08: "M12 2v2m0 5v3m0 5v5M4 4h14l3 2.5L18 9H4zM20 12H6l-3 2.5L6 17h14z",
  RW09: "M7 3 2 21M17 3l5 18M12 21v-5m0-4V4m-3 4 3-4 3 4",
  RW10: "M6 21V7q0-4 5-4h4M3 21h6m3-14 3-4h3l3 4zM16 11v4m-4-5-2 2m10-2 2 2",
  RW11: "M2 16h4q6-12 12 0h4M3 20h18M12 7V3M7 9 4 6m13 3 3-3",
  RW12: "M2 7h20v8H2zM5 15v6m14-6v6M8 7l-4 8m10-8-4 8m10-8-4 8",
  RW13: "M12 4a1.6 1.6 0 1 0 .1 0M5 12l4-4h4l3 4h4M11 9l-1 5-4 6m4-6 5 2 2 5",
  RW14: "M10 3a1.5 1.5 0 1 0 .1 0M10 8l1 6h6l3 5 2-1M10 9h6M7 10a6 6 0 1 0 7 8",
  RW15: "M5 18V6q0-3 3-3h8q3 0 3 3v12H5zm0-6h14M5 7h14M8 15h.2m7.6 0h.2M7 18v3m10-3v3",
  RW16: "M3 19 14 8m-6 6V7m3 4 7 1m-5-4q-2-7 5-5 7 4 0 9M3 22h18",
  RW17: "M2 18 9 5l7 13zm12-12 3-3 4 3-2 4zM18 15l2-2 2 3-3 2zM2 21h20",
  RW18: "M3 20h18M6 20l5-17h2l5 17M9 10h6M8 15h8",
  RW19: "M3 21V3m5 18V10l7-6 7 6m-2-1v12H8m5 0v-6h3v6M3 12h5",
  RW20: "M12 3 1.8 21h20.4zM12 9v5m0 3v.2",
  RW21: "M3 20v-4q0-5 6-5h6q5 0 5-6V3M9 21v-2q0-3 4-3h2q7 0 7-4M3 7h7m-3-3 3 3-3 3",
  RW22: "M12 2a10 10 0 1 0 .1 0M9 9a3 3 0 1 1 4 3l-1 1m0 4v.1",
} as const satisfies Record<CategoryId, string>;
export function CategoryIcon({
  id,
  size = 24,
  label,
}: {
  id: CategoryId;
  size?: number;
  label?: string;
}) {
  return (
    <svg
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      stroke="currentColor"
      strokeWidth={1.7}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-label={label}
      aria-hidden={!label}
      role={label ? "img" : undefined}
    >
      <path d={categoryPaths[id]} />
    </svg>
  );
}
