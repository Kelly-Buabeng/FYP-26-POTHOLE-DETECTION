import type { Audience } from "@/components/patterns/shell";
export const signInPath = (audience: Audience) =>
  audience === "authority" ? "/authority/auth/sign-in" : "/auth/sign-in";
export function destination(audience: Audience, requested: string | null) {
  if (audience === "authority") return "/authority";
  return requested &&
    /^\/citizen\/(?:account|notifications|report|reports(?:\/[a-z0-9-]+)?|explore(?:\/incidents\/[a-z0-9-]+)?)$/.test(
      requested,
    )
    ? requested
    : "/citizen";
}
export function signInFor(audience: Audience, path: string | null) {
  return signInPath(audience) + "?next=" + encodeURIComponent(destination(audience, path));
}
