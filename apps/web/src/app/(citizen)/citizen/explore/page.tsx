import { getTranslations } from "next-intl/server";
export default async function ExploreBoundary() {
  const t = await getTranslations("Citizen");
  return (
    <>
      <h1>{t("explore")}</h1>
      <p>{t("planned")}</p>
    </>
  );
}
