import { readFile } from "node:fs/promises";
import { mockMode } from "@/config/environment";

export async function GET() {
  if (!mockMode) return new Response(null, { status: 404 });
  const script = await readFile("node_modules/msw/lib/mockServiceWorker.js", "utf8");
  return new Response(script, {
    headers: { "Content-Type": "text/javascript", "Cache-Control": "no-store" },
  });
}
