import type { ReactNode } from "react";
import { AccessBoundary } from "@/features/authentication/access-boundary";
export default function AuthorityLayout({ children }: { children: ReactNode }) {
  return (
    <main id="main-content" tabIndex={-1}>
      <AccessBoundary audience="authority">{children}</AccessBoundary>
    </main>
  );
}
