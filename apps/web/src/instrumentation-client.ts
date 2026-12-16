declare global {
  interface Window {
    roadwatchMocks?: Promise<"ready" | "failed">;
  }
}
export {};
// Browser entry only. Never resolve msw/browser in the server renderer.
if (process.env.NODE_ENV === "development" && process.env.NEXT_PUBLIC_ENABLE_MOCKS === "true") {
  window.roadwatchMocks ??= import("./mocks/browser")
    .then((m) => m.startMocks())
    .then(
      () => "ready" as const,
      () => "failed" as const,
    );
}
