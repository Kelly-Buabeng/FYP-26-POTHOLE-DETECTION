import type { Metadata } from "next";
import type { ReactNode } from "react";
import Link from "next/link";
import { NextIntlClientProvider } from "next-intl";
import { getTranslations } from "next-intl/server";
import { FoundationProviders } from "@/components/providers";
import { regional } from "@/config/regional";
import "./globals.css";
import "@/styles/foundation.css";

export const metadata: Metadata = {
  title: "Roadwatch Ghana",
  description: "National road maintenance and infrastructure intelligence platform.",
};

export default async function RootLayout({ children }: { children: ReactNode }) {
  const t = await getTranslations("Common");
  return (
    <html lang={regional.locale}>
      <body>
        <a className="skip-link" href="#main-content">
          {t("skip")}
        </a>
        <header>
          <p>
            {t("product")} — {t("company")}
          </p>
          <nav aria-label={t("foundation")}>
            <Link href="/">{t("home")}</Link>
            <Link href="/citizen">{t("citizen")}</Link>
            <Link href="/authority">{t("authority")}</Link>
          </nav>
          <p>{t("notice")}</p>
        </header>
        <NextIntlClientProvider>
          <FoundationProviders>{children}</FoundationProviders>
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
