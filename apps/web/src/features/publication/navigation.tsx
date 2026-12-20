"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Menu, ArrowRight } from "lucide-react";
import { useStore } from "zustand";
import { useFoundation } from "@/components/providers";
import { canEnter } from "@/features/authentication/access-boundary";
import { Panel } from "@/components/ui/overlays";
import { IconButton } from "@/components/ui/controls";
import { Appearance } from "@/components/appearance";
import { Wordmark } from "@/components/brand";
const links = [
  ["/about", "About"],
  ["/how-it-works", "How it works"],
  ["/partnerships", "Partnerships"],
  ["/help", "Help and safety"],
  ["/impact", "Impact"],
  ["/contact", "Contact"],
  ["/auth/register", "Create a citizen account"],
  ["/authority/auth/sign-in", "Authority sign-in"],
];
export function SiteHeader() {
  const path = usePathname();
  const { store, mocksReady } = useFoundation();
  const session = useStore(store, (s) => s.session);
  const workspace =
    mocksReady && session && canEnter(session, session.audience) ? "/" + session.audience : null;
  const [open, setOpen] = useState(false);
  const items = links.map(([href, label]) => (
    <Link
      key={href}
      href={href}
      aria-current={path === href ? "page" : undefined}
      onClick={() => setOpen(false)}
    >
      {label}
    </Link>
  ));
  return (
    <header className="site-head">
      <Link href="/" aria-label="Roadwatch Ghana">
        <Wordmark />
      </Link>
      <nav aria-label="Main">{items.slice(0, 4)}</nav>
      <div className="rw-actions">
        <Appearance />
        <Link className="rw-btn" data-variant="primary" href={workspace ?? "/auth/sign-in"}>
          {workspace ? "Workspace" : "Sign in"}
          <ArrowRight size={16} aria-hidden />
        </Link>
        <div className="site-menu">
          <Panel
            open={open}
            onOpenChange={setOpen}
            title="Roadwatch Ghana"
            description="Public information and account access"
            kind="drawer"
            trigger={
              <IconButton label="Open menu">
                <Menu size={21} aria-hidden />
              </IconButton>
            }
          >
            <nav className="site-links" aria-label="Mobile">
              {items}
            </nav>
          </Panel>
        </div>
      </div>
    </header>
  );
}
