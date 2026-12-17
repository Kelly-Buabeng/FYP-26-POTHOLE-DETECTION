"use client";
import type { ReactNode } from "react";
import { usePathname } from "next/navigation";
import { signInFor } from "./destinations";
import Link from "next/link";
import { useStore } from "zustand";
import { useTranslations } from "next-intl";
import { useFoundation } from "@/components/providers";
import { simulationTime, mockMode } from "@/config/environment";
import { evaluateAccess } from "./access";
export function AccessBoundary({
  audience,
  children,
}: {
  audience: "citizen" | "authority";
  children: ReactNode;
}) {
  const path = usePathname();
  const t = useTranslations("Common");
  const { store, mockStatus } = useFoundation();
  const session = useStore(store, (s) => s.session);
  const expired = useStore(store, (s) => s.expired);
  const link = (
    <Link className="rw-link" href={signInFor(audience, path)}>
      {t("signIn")}
    </Link>
  );
  if (mockMode && mockStatus !== "ready")
    return <p role="status">{t(mockStatus === "failed" ? "failed" : "loading")}</p>;
  if (mockMode && canEnter(session, audience)) return <>{children}</>;
  const message = (
    <>
      <h1>{t("denied")}</h1>
      <p role="status">
        {!mockMode
          ? t("disabled")
          : expired
            ? "Your session has expired. Sign in again to continue."
            : t("deniedDetail")}
      </p>
      {link}
    </>
  );
  return mockMode && audience === "citizen" ? (
    <main id="main-content" className="site rw-stack py-16" tabIndex={-1}>
      {message}
      <Link href="/" className="rw-link">
        Public information
      </Link>
    </main>
  ) : (
    message
  );
}
export function canEnter(
  session: import("./models").MockSession | null,
  audience: "citizen" | "authority",
) {
  return (
    session?.audience === audience &&
    session.identity.status === "active" &&
    Date.parse(session.expiresAt) > Date.parse(simulationTime) &&
    (audience === "citizen"
      ? evaluateAccess({
          session,
          permission: "citizen_infrastructure.view",
          target: { id: "workspace", organizationId: null },
          fields: ["workspace"],
          now: Date.parse(simulationTime),
          facts: { FIELDS: true },
        }).allowed
      : evaluateAccess({
          session,
          permission: "authority_workspace.view",
          target: { id: "workspace", organizationId: session.organizationId },
          fields: ["workspace"],
          facts: { ORG: true },
          now: Date.parse(simulationTime),
        }).allowed)
  );
}
