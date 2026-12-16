"use client";
import type { ReactNode } from "react";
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
  const t = useTranslations("Common");
  const { store, mockStatus } = useFoundation();
  const session = useStore(store, (s) => s.session);
  if (!mockMode)
    return (
      <>
        <h1>{t("denied")}</h1>
        <p>{t("disabled")}</p>
      </>
    );
  if (mockStatus !== "ready")
    return <p role="status">{t(mockStatus === "failed" ? "failed" : "loading")}</p>;
  const valid = canEnter(session, audience);
  if (!valid)
    return (
      <>
        <h1>{t("denied")}</h1>
        <p>{t("deniedDetail")}</p>
        <Link href={audience === "citizen" ? "/auth/sign-in" : "/authority/auth/sign-in"}>
          {t("signIn")}
        </Link>
      </>
    );
  return <>{children}</>;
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
