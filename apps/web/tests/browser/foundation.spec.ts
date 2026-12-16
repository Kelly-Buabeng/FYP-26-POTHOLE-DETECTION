import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
const production = process.env.FOUNDATION_PRODUCTION === "true";
async function checkAccess(page: Page) {
  const result = await new AxeBuilder({ page }).analyze();
  expect(result.violations.map((v) => [v.id, v.nodes.map((n) => n.target)])).toEqual([]);
}
test("public startup, keyboard skip link and responsive layout", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: /Report a road issue/ })).toBeVisible();
  await page.keyboard.press("Tab");
  await expect(page.getByText("Skip to content")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("main")).toBeFocused();
  for (const [width, height] of [
    [1440, 900],
    [768, 1024],
    [390, 844],
  ]) {
    await page.setViewportSize({ width, height });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
  }
  await checkAccess(page);
});
test("guests cannot open either workspace or exploration", async ({ page }) => {
  for (const path of ["/citizen", "/citizen/explore", "/authority"]) {
    await page.goto(path);
    await expect(page.getByRole("heading", { name: "Access restricted" })).toBeVisible();
    await expect(page.getByLabel("Mock response scenario")).toHaveCount(0);
  }
  await checkAccess(page);
});
if (production) {
  test("production serves neither mock identity controls nor worker", async ({ page, request }) => {
    for (const path of ["/auth/sign-in", "/authority/auth/sign-in"]) {
      await page.goto(path);
      await expect(page.getByText(/Production authentication/)).toBeVisible();
      await expect(page.locator("select")).toHaveCount(0);
    }
    expect((await request.get("/mockServiceWorker.js")).status()).toBe(404);
    expect(
      await page.evaluate(async () => (await navigator.serviceWorker.getRegistrations()).length),
    ).toBe(0);
  });
} else {
  test("mock session, scoped data, failure recovery and logout", async ({ page }) => {
    await page.goto("/auth/sign-in");
    await page.getByText("Development tools", { exact: true }).click();
    await page.locator("#persona").selectOption("citizen");
    await page.getByRole("button", { name: "Use mock identity" }).click();
    await page.getByText("Development scenarios").click();
    await expect(page.getByText(/Synthetic blocked drain/)).toBeVisible();
    await expect(page.getByText(/Synthetic surface defect/)).toHaveCount(0);
    await checkAccess(page);
    const scenario = page.getByLabel("Mock response scenario");
    await scenario.selectOption("restricted");
    await expect(page.locator("footer").getByRole("alert")).toContainText("forbidden");
    await scenario.selectOption("empty");
    await expect(page.getByText("No matching synthetic incidents.")).toBeVisible();
    await scenario.selectOption("normal");
    await expect(page.getByText(/Synthetic blocked drain/)).toBeVisible();
    await page.getByRole("link", { name: "Authority workspace" }).click();
    await expect(page.getByRole("heading", { name: "Access restricted" })).toBeVisible();
    await page.getByRole("link", { name: "Access verification" }).click();
    await page.getByText("Development tools", { exact: true }).click();
    await page.locator("#persona").selectOption("officer");
    await page.getByRole("button", { name: "Use mock identity" }).click();
    await expect(page.getByRole("heading", { name: "Authority foundation" })).toBeVisible();
    await expect(page.getByText(/Synthetic blocked drain/)).toBeVisible();
    await page.getByRole("button", { name: "End mock session" }).click();
    await expect(page.getByRole("heading", { name: "Access restricted" })).toBeVisible();
  });
}
