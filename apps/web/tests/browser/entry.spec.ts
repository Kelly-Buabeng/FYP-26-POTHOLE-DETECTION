import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { publicPaths } from "../../src/features/publication/metadata";
const production = process.env.FOUNDATION_PRODUCTION === "true";
const identityPaths = [
  "/auth/sign-in",
  "/auth/register",
  "/auth/verify-email",
  "/auth/recovery",
  "/auth/reset",
  "/authority/auth/sign-in",
  "/authority/auth/invitation",
  "/authority/auth/verify",
  "/authority/auth/mfa",
  "/authority/auth/recovery",
];
const widths = [320, 390, 768, 1024, 1280, 1440];
async function fit(page: Page) {
  for (const width of widths) {
    await page.setViewportSize({ width, height: 850 });
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      page.url() + " at " + width,
    ).toBe(true);
  }
}
async function scan(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map((v) => [v.id, v.nodes.map((n) => n.target)])).toEqual([]);
}
const submit = (page: Page) => page.locator("main form").first().locator("[type=submit]").click();
async function account(page: Page, name: string, password = "preview-road") {
  await page.locator("#email").fill(name + "@example.test");
  if (await page.locator("#password").count()) await page.locator("#password").fill(password);
  await submit(page);
}
async function code(page: Page, value = "246810") {
  await page.locator("#code").fill(value);
  await submit(page);
}
test("public and identity paths, metadata, keyboard menu and responsive layout", async ({
  page,
}) => {
  test.setTimeout(180000);
  for (const path of [...publicPaths, ...identityPaths]) {
    const response = await page.goto(path);
    expect(response?.status(), path).toBe(200);
    await expect(page.locator("main h1")).toBeVisible();
    await expect(page).toHaveTitle(/Roadwatch Ghana/);
    if (identityPaths.includes(path)) {
      await expect(page.locator("meta[name=robots]")).toHaveAttribute("content", /noindex/);
      if (production) {
        await expect(page.locator("input,form,select")).toHaveCount(0);
        await expect(page.getByText(/Production authentication/)).toBeVisible();
      } else await expect(page.locator("main form").first()).toBeVisible();
    } else {
      await expect(page.locator('meta[property="og:title"]')).toHaveCount(1);
      if (production && path === "/contact") await expect(page.locator("form")).toHaveCount(0);
    }
    await fit(page);
    if (["/contact", "/help", "/auth/sign-in", "/authority/auth/sign-in"].includes(path))
      await scan(page);
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const menu = page.getByRole("button", { name: "Open menu" });
  await menu.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(menu).toBeFocused();
  await menu.click();
  await page.getByRole("dialog").getByText("Help and safety").click();
  await expect(page).toHaveURL(/\/help$/);
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await page.getByText("How do I start a report?").click();
  await expect(page.getByText(/Citizen registration is/)).toBeVisible();
  await page.locator("footer").getByText("Impact").click();
  await expect(page.getByText(/no approved impact figures/)).toBeVisible();
});
if (production) {
  test("restricted pages and discovery files expose no preview forms or private URLs", async ({
    page,
    request,
  }) => {
    for (const path of ["/authority", "/citizen", "/citizen/explore"]) {
      await page.goto(path);
      await expect(page.locator("meta[name=robots]")).toHaveAttribute("content", /noindex/);
      await expect(page.getByText(/Synthetic blocked/)).toHaveCount(0);
    }
    const robots = await (await request.get("/robots.txt")).text();
    expect(robots).toContain("/authority");
    const sitemap = await request.get("/sitemap.xml");
    expect(sitemap.status()).toBe(200);
    expect(await sitemap.text()).not.toMatch(/\/(authority|auth|citizen|design-system)/);
  });
} else {
  test("citizen registration, validation, verification expiry and resend", async ({ page }) => {
    await page.goto("/auth/register");
    await submit(page);
    await expect(page.locator("#email")).toBeFocused();
    await expect(page.locator("#email")).toHaveAttribute("aria-invalid", "true");
    await fit(page);
    await scan(page);
    await account(page, "ama");
    await expect(page).toHaveURL(/verify-email/);
    await code(page, "000000");
    await expect(page.getByRole("main").getByRole("alert")).toContainText("expired");
    await page.getByText("Resend verification code").click();
    await expect(page.getByRole("main").getByRole("status")).toContainText("No email");
    await code(page);
    await expect(page.getByText(/Email verified/)).toBeVisible();
    await page.getByText("Continue to sign-in").click();
    await expect(page).toHaveURL(/auth\/sign-in/);
    await account(page, "ama");
    await expect(page.getByRole("heading", { name: /Good morning/ })).toBeVisible();
  });
  test("safe return through sign-in, failed credentials, expiry and separation", async ({
    page,
  }) => {
    await page.goto("/citizen/explore");
    await page.getByText("Access verification").click();
    await page.getByRole("button", { name: "Show password" }).click();
    await expect(page.locator("#password")).toHaveAttribute("type", "text");
    await page.getByRole("button", { name: "Hide password" }).click();
    await account(page, "ama", "preview-wrong");
    await expect(page.getByRole("main").getByRole("alert")).toContainText("not recognised");
    await account(page, "ama");
    await expect(page.getByRole("heading", { name: "Explore" })).toBeVisible();
    await page.getByRole("link", { name: "Overview" }).click();
    await page.getByText("Development scenarios").click();
    await page.getByText("Simulate session expiry").click();
    await expect(page.getByText(/Your session has expired/)).toBeVisible();
    await expect(page.getByText(/Synthetic blocked/)).toHaveCount(0);
    await page.goto("/auth/sign-in?next=https%3A%2F%2Fexample.test");
    await account(page, "ama");
    await expect(page).toHaveURL(/\/citizen$/);
    await page.getByText("Development scenarios").click();
    await page.getByText("Authority workspace").click();
    await expect(page.getByRole("heading", { name: "Access restricted" })).toBeVisible();
  });
  test("invitation, activation, identity check and MFA gate", async ({ page }) => {
    await page.goto("/authority/auth/invitation");
    await code(page, "111111");
    await expect(page.getByRole("main").getByRole("alert")).toContainText("not recognised");
    await code(page, "000000");
    await expect(page.getByRole("main").getByRole("alert")).toContainText("expired");
    await code(page);
    await expect(page.getByText(/Synthetic Coastal/)).toBeVisible();
    await page.locator("#password").fill("preview-activate");
    await submit(page);
    await expect(page).toHaveURL(/auth\/verify$/);
    await code(page);
    await expect(page).toHaveURL(/auth\/mfa$/);
    await code(page, "111111");
    await expect(page.getByRole("main").getByRole("alert")).toBeFocused();
    await expect(page.getByText(/Synthetic blocked/)).toHaveCount(0);
    await code(page);
    await expect(page.getByRole("heading", { name: "Authority foundation" })).toBeVisible();
    await page.getByText("Simulate session expiry").click();
    await expect(page.getByText(/Your session has expired/)).toBeVisible();
  });
  test("institutional restrictions, no membership, cancellation and direct challenges", async ({
    page,
  }) => {
    await page.goto("/authority/auth/mfa");
    await code(page);
    await expect(page.getByRole("main").getByRole("alert")).toContainText("expired");
    await page.getByText("Cancel sign-in").click();
    await account(page, "suspended");
    await expect(page.getByRole("main").getByRole("alert")).toContainText("suspended");
    await account(page, "unassigned");
    await expect(page.getByRole("main").getByRole("alert")).toContainText("No active organisation");
    await account(page, "officer");
    await expect(page).toHaveURL(/mfa$/);
    await page.getByText("Cancel sign-in").click();
    await expect(page).toHaveURL(/sign-in$/);
    await page.goBack();
    await expect(page.getByText(/Synthetic blocked/)).toHaveCount(0);
  });
  test("MFA and switching assigned organisations replace the previous record set", async ({
    page,
  }) => {
    await page.goto("/authority/auth/sign-in");
    await account(page, "multi");
    await expect(page).toHaveURL(/mfa$/);
    await code(page);
    await expect(page.getByText(/Synthetic blocked drain/)).toBeVisible();
    const org = page.getByLabel("Active organisation");
    await org.selectOption("org-inland");
    await expect(page.getByText(/Synthetic surface defect/)).toBeVisible();
    await expect(page.getByText(/Synthetic blocked drain/)).toHaveCount(0);
    await org.selectOption("org-coastal");
    await expect(page.getByText(/Synthetic blocked drain/)).toBeVisible();
    await expect(page.getByText(/Synthetic surface defect/)).toHaveCount(0);
  });
  test("both recovery paths retain verification boundaries", async ({ page }) => {
    for (const prefix of ["/auth", "/authority/auth"]) {
      await page.goto(prefix + "/recovery");
      await account(page, "unknown");
      await expect(page.getByText(/No email was sent/)).toBeVisible();
      await page.getByText("Continue to reset").click();
      await page.locator("#password").fill("preview-reset");
      await code(page, "000000");
      await expect(page.getByRole("main").getByRole("alert")).toContainText("expired");
      await code(page);
      await page.getByText("Continue to sign-in").click();
      await expect(page).toHaveURL(new RegExp(prefix + "/sign-in$"));
    }
  });
  test("enquiry validates, retains text on outage and sends no content", async ({ page }) => {
    const payloads: string[] = [];
    page.on("request", (req) => {
      if (req.url().endsWith("/entry")) payloads.push(req.postData() ?? "");
    });
    await page.goto("/contact");
    await submit(page);
    await expect(page.locator("#contact-email")).toBeFocused();
    await page.locator("#contact-email").fill("error@example.test");
    await page.locator("#message").fill("Test detail");
    await submit(page);
    await expect(page.getByRole("main").getByRole("alert")).toContainText("failed");
    await expect(page.locator("#message")).toHaveValue("Test detail");
    await page.locator("#contact-email").fill("ama@example.test");
    await submit(page);
    await expect(page.getByText(/Nothing was sent/)).toBeVisible();
    expect(payloads).toHaveLength(2);
    expect(payloads.join()).not.toMatch(/example.test|Test detail/);
  });
}
