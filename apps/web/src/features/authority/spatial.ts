import type { Item } from "./domain";
export type Point = [number, number];
export type Box = [Point, Point];
const rad = Math.PI / 180,
  radius = 6371.0088;
// Local rectangles bounded by meridians and parallels on a mean-radius sphere.
export function distance([x, y]: Point, [u, v]: Point) {
  const a =
    Math.sin((rad * (v - y)) / 2) ** 2 +
    Math.cos(rad * y) * Math.cos(rad * v) * Math.sin((rad * (u - x)) / 2) ** 2;
  return 2 * radius * Math.asin(Math.sqrt(Math.min(1, a)));
}
export function areaKm([[x, y], [u, v]]: Box) {
  return radius ** 2 * Math.abs(rad * (u - x) * (Math.sin(rad * v) - Math.sin(rad * y)));
}
export function inside([[x, y], [u, v]]: Box, [lng, lat]: Point) {
  return (
    lng >= Math.min(x, u) && lng <= Math.max(x, u) && lat >= Math.min(y, v) && lat <= Math.max(y, v)
  );
}
export const position = (r: Item): Point => [r.place!.lng, r.place!.lat];
export function subset(rows: Item[], box: Box, mode: string, km: number) {
  return rows.filter(
    (r) =>
      r.place &&
      (mode === "All" ||
        (mode === "Radius" ? distance(box[0], position(r)) <= km : inside(box, position(r)))),
  );
}
export function density(rows: Item[], box: Box) {
  const area = areaKm(box),
    n = subset(rows, box, "Rectangle", 0).length;
  return [n, area.toFixed(2), area >= 0.005 ? (n / area).toFixed(2) : "—"];
}
