import { parseISO, isValid } from "date-fns";
import { regional } from "@/config/regional";
export function formatCurrency(value: number | null) {
  return value === null
    ? null
    : new Intl.NumberFormat(regional.locale, {
        style: "currency",
        currency: regional.currency,
      }).format(value);
}
export function formatTimestamp(value: string | null) {
  if (!value) return null;
  const date = parseISO(value);
  return isValid(date)
    ? new Intl.DateTimeFormat(regional.locale, {
        timeZone: regional.timeZone,
        dateStyle: "medium",
        timeStyle: "short",
      }).format(date)
    : null;
}

export function formatDistance(metres: number | null, unit: "meter" | "kilometer" = "meter") {
  if (metres === null || !Number.isFinite(metres) || metres < 0) return null;
  return new Intl.NumberFormat(regional.locale, {
    style: "unit",
    unit,
    maximumFractionDigits: 3,
  }).format(unit === "kilometer" ? metres / 1000 : metres);
}
