import { getTranslations } from "next-intl/server";
export default async function AuthorityPage() {
  if (process.env.NODE_ENV !== "development" || process.env.NEXT_PUBLIC_ENABLE_MOCKS !== "true")
    return null;
  const { FoundationProbe } = await import("@/components/foundation-probe");
  const t = await getTranslations("Authority");
  return (
    <>
      <h1>{t("title")}</h1>
      <p>{t("detail")}</p>
      <FoundationProbe />
    </>
  );
}
