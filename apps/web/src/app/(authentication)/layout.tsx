import type { ReactNode } from "react";
import Link from "next/link";
import { Wordmark } from "@/components/brand";
import { Appearance } from "@/components/appearance";
export const metadata = { robots: { index: false, follow: false } };
export default function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="site access-site">
      <header className="site-head">
        <Link href="/" aria-label="Roadwatch Ghana">
          <Wordmark />
        </Link>
        <div className="rw-actions">
          <Link href="/help">Help</Link>
          <Appearance />
        </div>
      </header>
      <main id="main-content" tabIndex={-1}>
        {children}
      </main>
      <footer className="rw-between">
        <span>A Neuvora Product</span>
        <div className="rw-actions">
          <Link href="/privacy">Privacy</Link>
          <Link href="/terms">Terms</Link>
        </div>
      </footer>
    </div>
  );
}
