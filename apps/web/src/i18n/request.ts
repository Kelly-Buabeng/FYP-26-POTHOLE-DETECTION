import { getRequestConfig } from "next-intl/server";
import { regional } from "@/config/regional";
export default getRequestConfig(async () => ({
  locale: regional.locale,
  timeZone: regional.timeZone,
  messages: (await import("../../messages/en-GH.json")).default,
}));
