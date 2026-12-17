import { QueryClient } from "@tanstack/react-query";
import { ApiError } from "./api-client";
import type { MockSession } from "@/features/authentication/models";
export function createQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 30_000,
        gcTime: 300_000,
        retry: (attempt, error) =>
          attempt < 1 &&
          error instanceof ApiError &&
          ["network", "unavailable"].includes(error.code),
        refetchOnWindowFocus: false,
      },
      mutations: { retry: false },
    },
  });
}
export function scopeKey(session: MockSession | null) {
  return [
    session?.identity.id ?? "anonymous",
    session?.organizationId ?? "personal",
    session?.revision ?? 0,
  ] as const;
}
export const queryKeys = {
  incidents: (s: MockSession, filters: object) =>
    ["scope", ...scopeKey(s), "incidents", filters] as const,
};
// Future accepted mutations invalidate only the current scope's affected domain.
// No automatic retries for mutations, denied requests, validation or conflicts.
