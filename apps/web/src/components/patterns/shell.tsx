import Link from "next/link";
import type { ReactNode } from "react";
import { getTranslations } from "next-intl/server";
import { Appearance } from "../appearance";
import { Wordmark } from "../brand";
import { AccessBoundary } from "@/features/authentication/access-boundary";
import { WorkspaceNav, SessionControl } from "./workspace-nav";
export type Audience = "citizen" | "authority";
export async function Shell({
  children,
  kind,
}: {
  children: ReactNode;
  kind: "public" | "authentication" | Audience;
}) {
  const t = await getTranslations("Common");
  const workspace = kind === "citizen" || kind === "authority";
  const brand = (
    <Link href="/" aria-label={t("product")}>
      <Wordmark compact={workspace} />
    </Link>
  );
  return (
    <div className="rw-shell" data-shell={kind}>
      <header className="rw-between">
        {brand}
        {!workspace && (
          <nav aria-label={t("foundation")} className="rw-actions">
            <Link href="/citizen">{t("citizen")}</Link>
            <Link href="/authority">{t("authority")}</Link>
          </nav>
        )}
        <div className="rw-actions">
          <Appearance />
          {workspace && <SessionControl audience={kind} />}
        </div>
      </header>
      <div className="rw-frame">
        {workspace && <WorkspaceNav audience={kind} />}
        <main id="main-content" tabIndex={-1} className="rw-stack">
          {workspace ? <AccessBoundary audience={kind}>{children}</AccessBoundary> : children}
        </main>
      </div>
      <footer className="rw-between">
        <span>{t("company")}</span>
        {workspace ? (
          <Link href="/" className="rw-link">
            {t("home")}
          </Link>
        ) : (
          <small>{t("notice")}</small>
        )}
      </footer>
    </div>
  );
}
