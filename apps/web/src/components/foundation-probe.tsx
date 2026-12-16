"use client";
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
  const [scenario, setScenario] = useState<MockScenario>("normal");
  const result = useIncidents(scenario);

  return (
    <section aria-label={t("foundation")}>
      <p>{t("synthetic")}</p>
      <p>{t("source")}</p>
      <label htmlFor="scenario">{t("scenario")}</label>
      <select
        id="scenario"
        value={scenario}
        onChange={(e) => setScenario(e.target.value as MockScenario)}
      >
        {mockScenarios.map((s) => (
          <option key={s} value={s}>
            {scenarios(s)}
          </option>
        ))}
      </select>
      {result.isPending ? (
        <p role="status">{t("loading")}</p>
      ) : result.isError ? (
        <div role="alert">
          <p>
            {t("unavailable", {
              code: result.error instanceof ApiError ? result.error.code : "unknown",
            })}
          </p>
          <button onClick={() => void result.refetch()}>{t("retry")}</button>
        </div>
      ) : (
        <>
          <p role="status">{t("status", { quality: quality(result.data.meta.quality) })}</p>
          <p>{formatTimestamp(result.data.meta.asOf)}</p>
          {result.data.data.length === 0 ? (
            <p>{t("noData")}</p>
          ) : (
            <>
              <p>{t("count", { count: result.data.data.length })}</p>
              <ul>
                {result.data.data.map((i) => (
                  <li key={i.id}>{i.title}</li>
                ))}
              </ul>
            </>
          )}
        </>
      )}
      <p>
        <button onClick={() => void store.getState().end()}>{t("signOut")}</button>{" "}
        <Link href="/auth/sign-in">{t("selection")}</Link>
      </p>
    </section>
  );
}
