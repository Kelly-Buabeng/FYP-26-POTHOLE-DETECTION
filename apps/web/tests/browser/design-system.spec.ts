import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
const production = process.env.FOUNDATION_PRODUCTION === "true";
const sizes = [320, 390, 768, 1024, 1280, 1440];
async function fits(page: Page) {
  for (const width of sizes) {
    await page.setViewportSize({ width, height: 900 });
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
test("appearance survives a reload, respects system changes and reduced motion", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "dark", reducedMotion: "reduce" });
  await page.goto("/");
  const html = page.locator("html");
  await expect(html).toHaveAttribute("data-tone", "dark");
  await expect
    .poll(() =>
      page.evaluate(() =>
        getComputedStyle(document.documentElement).getPropertyValue("--standard").trim(),
      ),
    )
    .toMatch(/^0m?s$/);
  await scan(page);
  await page.emulateMedia({ colorScheme: "light" });
  await expect(html).toHaveAttribute("data-tone", "light");
  await page.getByRole("button", { name: /Appearance/ }).click();
  await page.getByLabel("Dark", { exact: true }).check();
  await page.reload();
  await expect(html).toHaveAttribute("data-tone", "dark");
  await fits(page);
  const font = await page.evaluate(async () => {
    await document.fonts.ready;
    const family = getComputedStyle(document.body).fontFamily.split(",")[0];
    return {
      family,
      loaded: [...document.fonts].some(
        (face) =>
          face.family.replaceAll('"', "") === family.replaceAll('"', "") &&
          face.status === "loaded",
      ),
    };
  });
  expect(font.family).toMatch(/inter/i);
  expect(font.loaded).toBe(true);
});
if (production) {
  test("development catalogue returns 404", async ({ request }) => {
    expect((await request.get("/citizen-map/maplibre-gl-worker.mjs")).status()).toBe(404);
    const response = await request.get("/design-system");
    expect(response.status()).toBe(404);
    expect(await response.text()).not.toContain("Component families");
    const base = ".next/static";
    const chunks = readdirSync(base, { recursive: true }).filter(
      (file): file is string => typeof file === "string" && file.endsWith(".js"),
    );
    expect(chunks.length).toBeGreaterThan(0);
    expect(
      chunks.filter((file) =>
        /Component families|Only synthetic examples|Fictional geometry|Neuvora · Synthetic geography|Simulate offline|coastal-register|Coastal planning review|Simulated outlook|Executive overview|Operations overview|Confirm schedule|report-castle|preview-road|Simulate enquiry|Use officer@example/.test(
          readFileSync(join(base, file), "utf8"),
        ),
      ),
    ).toEqual([]);
  });
} else {
  test("responsive specimen, validation, keyboard overlays, analytics and geography", async ({
    page,
  }) => {
    test.setTimeout(120000);
    const exceptions: string[] = [];
    page.on("pageerror", (e) => exceptions.push(e.message));
    await page.goto("/design-system");
    await expect(page.getByRole("heading", { name: "Design system" })).toBeVisible();
    await page.getByText("Validate", { exact: true }).click();
    await expect(page.getByLabel("Label", { exact: true })).toBeFocused();
    await page.getByLabel("Label", { exact: true }).fill("Example");
    await page.getByText("Validate", { exact: true }).click();
    await expect(page.getByText(/Validated locally/)).toBeVisible();
    for (const name of ["Controls", "Reporting", "Operations", "Analytics", "Map", "Feedback"]) {
      await page.getByRole("tab", { name, exact: true }).click();
      await fits(page);
      await page.setViewportSize({ width: 390, height: 844 });
      if (name === "Controls") {
        for (const kind of ["dialog", "sheet", "drawer"]) {
          const trigger = page.getByText("Open " + kind);
          await trigger.click();
          await expect(page.getByRole("dialog")).toBeVisible();
          await page.keyboard.press("Escape");
          await expect(trigger).toBeFocused();
        }
      }
      if (name === "Reporting") {
        await page.getByRole("combobox", { name: "Category" }).fill("Unclassified");
        await page.keyboard.press("Enter");
        await expect(page.getByText("Unclassified issue")).toBeVisible();
      }
      if (name === "Analytics") {
        await page.getByRole("switch").check();
        await expect(page.getByText("Partial data", { exact: true })).toBeVisible();
        await page.getByText("View data table").click();
      }
      if (name === "Map") {
        await page.getByRole("button", { name: "View location list" }).click();
        await page
          .getByRole("dialog")
          .getByText(/Signal outage/)
          .first()
          .click();
        await page.keyboard.press("Escape");
        await expect(page.getByRole("button", { name: /Signal outage, High/ })).toHaveAttribute(
          "aria-pressed",
          "true",
        );
      }
      await scan(page);
    }
    expect(exceptions).toEqual([]);
  });
  test("permission-aware shells adapt on narrow screens", async ({ page }) => {
    test.setTimeout(90000);
    for (const persona of ["citizen", "officer"]) {
      await page.goto("/auth/sign-in");
      await fits(page);
      await page.getByText("Development tools", { exact: true }).click();
      await page.locator("#persona").selectOption(persona);
      await page.getByText("Use mock identity").click();
      if (persona === "citizen") await page.getByText("Development scenarios").click();
      await expect(page.getByText(/Synthetic blocked drain/)).toBeVisible();
      await fits(page);
      await page.setViewportSize({ width: 390, height: 844 });
      if (persona === "citizen") {
        await page.getByRole("link", { name: "Explore", exact: true }).click();
        await expect(page.getByRole("heading", { name: "Explore" })).toBeVisible();
        await expect(page.getByRole("link", { name: "Explore", exact: true })).toHaveAttribute(
          "aria-current",
          "page",
        );
      } else {
        await page.getByRole("button", { name: "Open navigation" }).click();
        await expect(page.getByRole("dialog")).toBeVisible();
        await page.keyboard.press("Escape");
      }
      await scan(page);
    }
  });
}
