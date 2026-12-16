import Link from "next/link";
import type { ReactNode } from "react";
import { getTranslations } from "next-intl/server";
import { Appearance } from "../appearance";
import { Wordmark } from "../brand";
import { AccessBoundary } from "@/features/authentication/access-boundary";
import { WorkspaceNav, SessionControl } from "./workspace-nav";
export type Audience = "citizen" | "authority";
export async function Shell({ children, kind }: { children: ReactNode; kind: Audience }) {
  const t = await getTranslations("Common");
  const brand = (
    <Link href="/" aria-label={t("product")}>
      <Wordmark compact />
    </Link>
  );
  return (
    <div className="rw-shell" data-shell={kind}>
      <header className="rw-between">
        {brand}
        <div className="rw-actions">
          <Appearance />
          <SessionControl audience={kind} />
        </div>
      </header>
      <div className="rw-frame">
        <WorkspaceNav audience={kind} />
        <main id="main-content" tabIndex={-1} className="rw-stack">
          <AccessBoundary audience={kind}>{children}</AccessBoundary>
        </main>
      </div>
      <footer className="rw-between">
        <span>{t("company")}</span>

        <Link href="/" className="rw-link">
          {t("home")}
        </Link>
      </footer>
    </div>
  );
}
