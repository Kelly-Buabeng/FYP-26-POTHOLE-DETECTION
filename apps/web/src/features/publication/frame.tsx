import type { ReactNode } from "react";
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { SiteHeader } from "./navigation";
export function NextLink({ href, children }: { href: string; children: ReactNode }) {
  return (
    <Link className="site-next" href={href}>
      {children}
      <ArrowUpRight size={18} aria-hidden />
    </Link>
  );
}
export function PublicFrame({ children }: { children: ReactNode }) {
  return (
    <div className="site">
      <SiteHeader />
      <main tabIndex={-1} id="main-content">
        {children}
      </main>
      <footer className="site-foot">
        <div>
          <strong>Roadwatch Ghana</strong>
          <p>A Neuvora Product</p>
        </div>
        <nav aria-label="Discover">
          <Link href="/about">About</Link>
          <Link href="/how-it-works">How it works</Link>
          <Link href="/impact">Impact</Link>
          <Link href="/partnerships">Partnerships</Link>
        </nav>
        <nav aria-label="Access and support">
          <Link href="/auth/register">Create a citizen account</Link>
          <Link href="/authority/auth/sign-in">Authority sign-in</Link>
          <Link href="/help">Help and safety</Link>
          <Link href="/contact">Contact</Link>
        </nav>
        <nav aria-label="Policies">
          <Link href="/privacy">Privacy</Link>
          <Link href="/terms">Terms</Link>
          <Link href="/accessibility">Accessibility</Link>
        </nav>
      </footer>
    </div>
  );
}
