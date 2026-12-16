import type { Metadata } from "next";
import type { ReactNode } from "react";
import localFont from "next/font/local";
import { NextIntlClientProvider } from "next-intl";
import { getTranslations } from "next-intl/server";
import { FoundationProviders } from "@/components/providers";
import { regional } from "@/config/regional";
import "./globals.css";
const inter = localFont({
  src: "../../docs/design/inter.woff2",
  weight: "100 900",
  display: "swap",
  variable: "--inter",
  fallback: ["Segoe UI", "Arial", "sans-serif"],
});
// Only a non-sensitive appearance preference is read before first paint.
const initialAppearance = `(()=>{let m="system";try{const p=localStorage.getItem("rw:appearance");if(p==="dark"||p==="light")m=p}catch{}const d=document.documentElement.dataset;d.preference=m;d.tone=m==="system"?(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"):m})()`;

export const metadata: Metadata = {
  title: "Roadwatch Ghana",
  description: "National road maintenance and infrastructure intelligence platform.",
};

export default async function RootLayout({ children }: { children: ReactNode }) {
  const t = await getTranslations("Common");
  return (
    <html lang={regional.locale} className={inter.variable} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: initialAppearance }} />
      </head>
      <body>
        <a className="skip-link" href="#main-content">
          {t("skip")}
        </a>

        <NextIntlClientProvider>
          <FoundationProviders>{children}</FoundationProviders>
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
