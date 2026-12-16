import { getTranslations } from "next-intl/server";
import { mockMode } from "@/config/environment";
export async function FoundationAccessPage() {
  const [t, common] = await Promise.all([getTranslations("Auth"), getTranslations("Common")]);
  if (process.env.NODE_ENV !== "development" || !mockMode)
    return (
      <>
        <h1>{t("title")}</h1>
        <p>{t("detail")}</p>
        <p>{common("disabled")}</p>
      </>
    );
  const Controls = (await import("./mock-identity-controls")).default;
  return (
    <>
      <h1>{t("title")}</h1>
      <p>{t("detail")}</p>
      <p>{common("privacy")}</p>
      <Controls />
    </>
  );
}
