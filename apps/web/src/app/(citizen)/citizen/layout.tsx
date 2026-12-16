import type { ReactNode } from "react";
import { AccessBoundary } from "@/features/authentication/access-boundary";
export default function CitizenLayout({ children }: { children: ReactNode }) {
  return (
    <main id="main-content" tabIndex={-1}>
      <AccessBoundary audience="citizen">{children}</AccessBoundary>
    </main>
  );
}
