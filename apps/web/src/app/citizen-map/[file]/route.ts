import { readFile } from "node:fs/promises";
import { mockMode } from "@/config/environment";
// Keep the module worker and its sibling import together under a fixed local origin.
export async function GET(_request: Request, { params }: { params: Promise<{ file: string }> }) {
  if (!mockMode) return new Response(null, { status: 404 });
  const { file } = await params;
  const path =
    file === "maplibre-gl-worker.mjs"
      ? "node_modules/maplibre-gl/dist/maplibre-gl-worker.mjs"
      : file === "maplibre-gl-shared.mjs"
        ? "node_modules/maplibre-gl/dist/maplibre-gl-shared.mjs"
        : null;
  if (!path) return new Response(null, { status: 404 });
  return new Response(await readFile(path, "utf8"), {
    headers: { "Content-Type": "text/javascript", "Cache-Control": "no-cache" },
  });
}
