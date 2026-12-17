import { createStore } from "zustand/vanilla";
import type { QueryClient } from "@tanstack/react-query";
import type { MockSession } from "@/features/authentication/models";
export interface SessionState {
  session: MockSession | null;
  revision: number;
  cleanupOwner: string | null;
  ending: boolean;
  expired: boolean;
  end: (expired?: boolean) => Promise<boolean>;
  replace: (session: MockSession | null) => void;
}
export function createSessionStore(queryClient: QueryClient) {
  return createStore<SessionState>((set, get) => ({
    session: null,
    revision: 0,
    cleanupOwner: null,
    ending: false,
    expired: false,
    async end(expired = false) {
      if (get().ending) return false;
      const owner = get().cleanupOwner ?? get().session?.identity.id;
      get().replace(null);
      set({ expired });
      if (!owner) return true;
      set({ ending: true });
      try {
        const { createDraftRepository } = await import("@/lib/persistence/drafts");
        const repository = createDraftRepository();
        try {
          const result = await repository.clearOwner(owner);
          set({ cleanupOwner: result.ok ? null : owner });
          return result.ok;
        } finally {
          repository.close();
        }
      } catch {
        set({ cleanupOwner: owner });
        return false;
      } finally {
        set({ ending: false });
      }
    },
    replace(session) {
      // Cancel before clearing; query functions consume AbortSignal. New scope keys
      // prevent late responses from becoming another identity's data.
      void queryClient.cancelQueries();
      queryClient.clear();
      const revision = get().revision + 1;
      set({ revision, expired: false, session: session ? { ...session, revision } : null });
    },
  }));
}
