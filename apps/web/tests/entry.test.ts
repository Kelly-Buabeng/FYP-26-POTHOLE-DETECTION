import { resolvePersona } from "@/mocks/fixtures";
import { test, expect } from "vitest";
import { createApiClient } from "@/services/api-client";
import { entryRequest, entryResult } from "@/mocks/entry-contract";
import { createEntryFlow } from "@/mocks/entry-flow";
import { scenarioFor } from "@/mocks/entry-scenario";
import { destination } from "@/features/authentication/destinations";
import { schemaFor } from "@/features/authentication/entry-fields";
import { mockApiPath } from "@/config/environment";
import { publicPaths } from "@/features/publication/metadata";
test("only audience-specific, recognised destinations can resume", () => {
  for (const input of [
    null,
    "https://example.test",
    "//other",
    "/citizen/explore?next=//other",
    "/citizen/../authority",
    "/authority",
    "/citizen/%2F",
    "/citizen/explore#test",
  ]) {
    expect(destination("citizen", input)).toBe("/citizen");
  }
  expect(destination("citizen", "/citizen/explore")).toBe("/citizen/explore");
  expect(destination("authority", "/citizen/explore")).toBe("/authority");
});
test("the public registry excludes identity and operational destinations", () => {
  expect(new Set(publicPaths).size).toBe(10);
  expect(publicPaths.some((path) => /^\/(authority|auth|citizen|design-system)/.test(path))).toBe(
    false,
  );
});
test("fixture-only form and transport validation", () => {
  expect(
    schemaFor("register").safeParse({ email: "person@example.org", password: "preview-demo" })
      .success,
  ).toBe(false);
  expect(schemaFor("reset").safeParse({ password: "preview-demo", code: "123" }).success).toBe(
    false,
  );
  expect(
    entryRequest.safeParse({ action: "institution", scenario: "normal", password: "unexpected" })
      .success,
  ).toBe(false);
  expect(
    scenarioFor("institution", {
      email: "ama@example.test",
      password: "preview-road",
      code: undefined,
    }),
  ).toBe("invalid");
  expect(
    scenarioFor("sign-in", {
      email: "officer@example.test",
      password: "preview-road",
      code: undefined,
    }),
  ).toBe("invalid");
});
test("invitation order, cancellation and MFA replay fail closed", () => {
  const run = createEntryFlow();
  const check = (action: "activate" | "verify" | "mfa" | "institution" | "cancel" | "invitation") =>
    run({ action, scenario: "normal" });
  expect(check("activate")).toBe("expired");
  expect(check("verify")).toBe("expired");
  expect(check("institution")).toBe("challenge");
  check("cancel");
  expect(check("mfa")).toBe("expired");
  check("invitation");
  check("activate");
  expect(check("verify")).toBe("challenge");
  expect(check("mfa")).toBe("officer");
  expect(check("mfa")).toBe("expired");
});
test("typed mock endpoint withholds entry after suspension and handles outages", async () => {
  const api = createApiClient({ baseUrl: "http://localhost" + mockApiPath });
  const post = (action: string, scenario: string) =>
    api.request("/entry", entryResult, {
      method: "POST",
      body: JSON.stringify({ action, scenario }),
    });
  await expect(post("institution", "restricted")).resolves.toBe("restricted");
  await expect(post("mfa", "normal")).resolves.toBe("expired");
  await expect(post("enquiry", "error")).rejects.toMatchObject({ code: "unavailable" });
});
test("the two-organisation fixture accepts only associated offices", () => {
  expect(resolvePersona("multi", "another-office")).toBeNull();
  expect(resolvePersona("multi", "org-inland")?.grants[0].jurisdictionIds).toEqual(["area-inland"]);
});
test("registration requires successful verification and survives an expired code", () => {
  const run = createEntryFlow();
  expect(run({ action: "register", scenario: "normal" })).toBe("accepted");
  expect(run({ action: "verify-email", scenario: "expired" })).toBe("expired");
  expect(run({ action: "sign-in", scenario: "normal" })).toBe("pending");
  expect(run({ action: "verify-email", scenario: "normal" })).toBe("accepted");
  expect(run({ action: "sign-in", scenario: "normal" })).toBe("citizen");
});
