// Browser-exposed configuration contains no credentials or provider secrets.
export function mocksAllowed(mode: string | undefined, enabled: string | undefined) {
  return mode === "development" && enabled === "true";
}
export const mockMode = mocksAllowed(process.env.NODE_ENV, process.env.NEXT_PUBLIC_ENABLE_MOCKS);
export const mockApiPath = "/__roadwatch_mock/v1";

export const simulationTime = "2026-12-16T09:00:00Z";
