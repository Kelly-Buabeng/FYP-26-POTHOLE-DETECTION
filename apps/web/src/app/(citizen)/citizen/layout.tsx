import type { ReactNode } from "react";
import { Shell } from "@/components/patterns/shell";
import { mockMode } from "@/config/environment";
import { AccessBoundary } from "@/features/authentication/access-boundary";
export default async function Layout({ children }: { children: ReactNode }) {
  if (process.env.NODE_ENV === "development" && mockMode) {
    const { CitizenArea } = await import("@/features/citizen/area");
    return (
      <div className="citizen-boundary">
        <AccessBoundary audience="citizen">
          <CitizenArea>{children}</CitizenArea>
        </AccessBoundary>
      </div>
    );
  }
  return <Shell kind="citizen">{children}</Shell>;
}
export const metadata = { robots: { index: false, follow: false } };
