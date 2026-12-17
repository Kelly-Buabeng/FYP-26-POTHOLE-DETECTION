import type { ReactNode } from "react";
import { Shell } from "@/components/patterns/shell";
export default function Layout({ children }: { children: ReactNode }) {
  return <Shell kind="authority">{children}</Shell>;
}
export const metadata = { robots: { index: false, follow: false } };
