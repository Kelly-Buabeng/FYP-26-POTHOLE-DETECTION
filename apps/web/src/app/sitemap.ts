import type { MetadataRoute } from "next";
import { publicPaths, siteOrigin } from "@/features/publication/metadata";
export default function sitemap(): MetadataRoute.Sitemap {
  return siteOrigin ? publicPaths.map((path) => ({ url: siteOrigin + path })) : [];
}
