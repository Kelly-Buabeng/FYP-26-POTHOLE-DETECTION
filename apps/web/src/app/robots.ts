import type { MetadataRoute } from "next";
import { siteOrigin } from "@/features/publication/metadata";
export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      disallow: ["/auth/", "/authority", "/citizen", "/design-system", "/__roadwatch_mock/"],
    },
    sitemap: siteOrigin ? siteOrigin + "/sitemap.xml" : undefined,
  };
}
