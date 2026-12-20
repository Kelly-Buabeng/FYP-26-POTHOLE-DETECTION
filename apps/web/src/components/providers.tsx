"use client";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { useStore } from "zustand";
import { useTranslations } from "next-intl";
import { QueryClientProvider } from "@tanstack/react-query";
import { createQueryClient } from "@/services/query-client";
import { createSessionStore } from "@/stores/session-store";
import { mockMode } from "@/config/environment";
interface FoundationContext {
  store: ReturnType<typeof createSessionStore>;
  mocksReady: boolean;
  mockStatus: "disabled" | "loading" | "ready" | "failed";
}
const Context = createContext<FoundationContext | null>(null);
export function FoundationProviders({ children }: { children: ReactNode }) {
  const [queryClient] = useState(createQueryClient);
  const [store] = useState(() => createSessionStore(queryClient));
  const t = useTranslations("Common");
  const failed = useStore(store, (s) => !!s.cleanupOwner);
  const ending = useStore(store, (s) => s.ending);
  const [status, setStatus] = useState<FoundationContext["mockStatus"]>(
    mockMode ? "loading" : "disabled",
  );
  useEffect(() => {
    if (!mockMode) return;
    let active = true;
    void (window.roadwatchMocks ?? Promise.resolve("failed" as const)).then((status) => {
      if (active) setStatus(status);
    });
    return () => {
      active = false;
    };
  }, []);
  return (
    <QueryClientProvider client={queryClient}>
      <Context.Provider value={{ store, mocksReady: status === "ready", mockStatus: status }}>
        {failed && (
          <div role="alert">
            {t("storageFailure")}{" "}
            <button disabled={ending} onClick={() => void store.getState().end()}>
              {t("retry")}
            </button>
          </div>
        )}
        {children}
      </Context.Provider>
    </QueryClientProvider>
  );
}
export function useFoundation() {
  const context = useContext(Context);
  if (!context) throw new Error("Foundation provider missing");
  return context;
}
