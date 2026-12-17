import type { Metadata } from "next";
import copy from "../../../messages/public.en-GH.json";
export const publicPaths = Object.keys(copy).map((key) => (key === "home" ? "/" : "/" + key));
export const siteOrigin =
  process.env.ROADWATCH_SITE_ORIGIN &&
  /^https:\/\/[a-z0-9.-]+$/i.test(process.env.ROADWATCH_SITE_ORIGIN)
    ? new URL(process.env.ROADWATCH_SITE_ORIGIN).origin
    : undefined;
export function publicMetadata(key: keyof typeof copy): Metadata {
  const page = copy[key];
  const title =
    key === "home"
      ? "Roadwatch Ghana · Road maintenance and monitoring"
      : page.title + " · Roadwatch Ghana";
  const url = siteOrigin ? siteOrigin + (key === "home" ? "/" : "/" + key) : undefined;
  return {
    title,
    description: page.description,
    alternates: url ? { canonical: url } : undefined,
    openGraph: {
      title,
      description: page.description,
      type: "website",
      siteName: "Roadwatch Ghana",
      locale: "en_GH",
      url,
    },
    twitter: { card: "summary", title, description: page.description },
  };
}
