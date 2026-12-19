import type { ReactNode } from "react";
import { Shell } from "@/components/patterns/shell";
export default function Layout({ children }: { children: ReactNode }) {
  if (process.env.NODE_ENV === "development" && process.env.NEXT_PUBLIC_ENABLE_MOCKS === "true")
    return <>{children}</>;
  return <Shell kind="authority">{children}</Shell>;
}
export const metadata = { robots: { index: false, follow: false } };
