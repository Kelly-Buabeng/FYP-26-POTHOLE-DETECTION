"use client";
import { useQuery } from "@tanstack/react-query";
import { createApiClient } from "@/services/api-client";
import { createIncidentService } from "@/features/incidents/service";
import { queryKeys } from "@/services/query-client";
import { mockMode, mockApiPath } from "@/config/environment";
import { useFoundation } from "@/components/providers";
import { useStore } from "zustand";
import type { MockScenario } from "@/services/contracts";

export function useIncidents(scenario: MockScenario) {
  const { store, mocksReady } = useFoundation();
  const session = useStore(store, (s) => s.session);
  return useQuery({
    queryKey: session ? queryKeys.incidents(session, { scenario }) : ["anonymous", "incidents"],
    enabled: mockMode && mocksReady && !!session,
    queryFn: ({ signal }) => {
      if (!mockMode || !session) throw new Error("Mock service is disabled");
      const service = createIncidentService(
        createApiClient({
          baseUrl: window.location.origin + mockApiPath,
          headers: () => ({
            "x-mock-persona": session.identity.id,
            "x-mock-organization": session.organizationId ?? "personal",
            "x-mock-scenario": scenario,
          }),
        }),
      );
      return service.list({}, signal);
    },
  });
}
