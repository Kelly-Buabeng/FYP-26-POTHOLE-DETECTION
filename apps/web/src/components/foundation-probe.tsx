"use client";
import { useStore } from "zustand";
import { organizations, resolvePersona } from "@/mocks/fixtures";
import { canEnter } from "@/features/authentication/access-boundary";
import { CategoryIcon } from "@/features/reporting/category-icon";
import { Button, Select } from "@/components/ui/controls";
import { useState } from "react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useFoundation } from "./providers";
import { useIncidents } from "@/hooks/use-incidents";
import { mockScenarios, type MockScenario } from "@/services/contracts";
import { ApiError } from "@/services/api-client";
import { formatTimestamp } from "@/lib/formatting";
export function FoundationProbe() {
  const t = useTranslations("Common"),
    scenarios = useTranslations("Scenarios"),
    quality = useTranslations("Quality");
  const { store } = useFoundation();
  const session = useStore(store, (s) => s.session);
  const assigned = organizations.filter((o) =>
    session?.memberships.some((m) => m.active && o.id === m.organizationId),
  );
  const [scenario, setScenario] = useState<MockScenario>("normal");
  const result = useIncidents(scenario);

  return (
    <section className="rw-stack" aria-label={t("foundation")}>
      {session?.audience === "authority" && assigned.length > 1 && (
        <label className="rw-label">
          Active organisation
          <Select
            value={session.organizationId ?? ""}
            onChange={(event) => {
              const next = resolvePersona(session.identity.id, event.target.value);
              if (next?.organizationId === event.target.value && canEnter(next, "authority"))
                store.getState().replace(next);
            }}
          >
            {assigned.map((o) => (
              <option key={o.id} value={o.id}>
                {o.name}
              </option>
            ))}
          </Select>
        </label>
      )}
      <div className="rw-between rw-inset">
        <div>
          <b>{t("synthetic")}</b>
          <p>{t("source")}</p>
        </div>
        <div className="rw-label">
          <label htmlFor="scenario">{t("scenario")}</label>
          <Select
            id="scenario"
            value={scenario}
            onChange={(e) => setScenario(e.target.value as MockScenario)}
          >
            {mockScenarios.map((s) => (
              <option key={s} value={s}>
                {scenarios(s)}
              </option>
            ))}
          </Select>
        </div>
      </div>
      {result.isPending ? (
        <p role="status">{t("loading")}</p>
      ) : result.isError ? (
        <div role="alert">
          <p>
            {t("unavailable", {
              code: result.error instanceof ApiError ? result.error.code : "unknown",
            })}
          </p>
          <Button onClick={() => void result.refetch()}>{t("retry")}</Button>
        </div>
      ) : (
        <>
          <div className="rw-between text-sm">
            <p role="status">{t("status", { quality: quality(result.data.meta.quality) })}</p>
            <p>{formatTimestamp(result.data.meta.asOf)}</p>
          </div>
          {result.data.data.length === 0 ? (
            <p>{t("noData")}</p>
          ) : (
            <>
              <p>{t("count", { count: result.data.data.length })}</p>
              <ul>
                {result.data.data.map((i) => (
                  <li className="rw-between border-y border-divider py-5" key={i.id}>
                    <div className="flex items-center gap-3">
                      <CategoryIcon id={i.categoryId} />
                      <b>{i.title}</b>
                    </div>
                    <small>{formatTimestamp(i.updatedAt)}</small>
                    <span>{i.stage}</span>
                  </li>
                ))}
              </ul>
            </>
          )}
        </>
      )}
      <p className="rw-actions text-sm">
        <Button variant="outline" onClick={() => void store.getState().end()}>
          {t("signOut")}
        </Button>{" "}
        <Button variant="outline" onClick={() => void store.getState().end(true)}>
          Simulate session expiry
        </Button>
        <Link href="/auth/sign-in">{t("selection")}</Link>{" "}
        <Link href="/authority">{t("authority")}</Link>
      </p>
    </section>
  );
}
