import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
const production = process.env.FOUNDATION_PRODUCTION === "true";
const capture = process.env.AUTHORITY_REVIEW === "true";
async function enter(page: Page, persona: string) {
  await page.goto("/authority/auth/sign-in");
  await expect(page.locator("#persona")).toBeAttached({ timeout: 15000 });
  if (!(await page.locator("#persona").isVisible()))
    await page.getByText("Development tools", { exact: true }).click();
  await page.locator("#persona").selectOption(persona);
  await page.getByText("Use mock identity").click();
  await expect(page.locator("main h1")).toContainText(/overview|workspace/i, { timeout: 30000 });
}
async function nav(page: Page, name: string) {
  if ((page.viewportSize()?.width ?? 1280) <= 1000)
    await page.getByRole("button", { name: "Open navigation" }).click();
  await page
    .getByRole("navigation", { name: "Authority navigation" })
    .getByRole("link", { name, exact: true })
    .click();
  await expect(page.locator("main h1")).toBeVisible({ timeout: 10000 });
}
async function scan(page: Page) {
  const results = await new AxeBuilder({ page }).analyze();
  expect
    .soft(results.violations.map((v) => [v.id, v.nodes.slice(0, 3).map((n) => n.target)]))
    .toEqual([]);
}
test("intelligence and reports require a valid office session", async ({ page }) => {
  for (const path of ["intelligence?view=geography", "reports"]) {
    await page.goto("/authority/" + path);
    await expect(page.getByRole("heading", { name: "Access restricted" })).toBeVisible({
      timeout: 20000,
    });
    await expect(page.locator(".in-centre")).toHaveCount(0);
  }
});
if (!production) {
  test("intelligence controls, scope, keyboard and CSV retrieval", async ({ page }) => {
    test.setTimeout(100000);
    page.setDefaultTimeout(18000);
    await enter(page, "portfolio");
    await nav(page, "Analytics");
    const filters = page
      .locator(".in-centre")
      .getByRole("button", { name: "Filters", exact: true });
    await expect(page.locator(".au-chart svg")).toBeVisible();
    await filters.press("Enter");
    await expect(filters).toHaveAttribute("aria-expanded", "true");
    await page.getByRole("combobox", { name: "Severity", exact: true }).selectOption("Critical");
    await expect(page).toHaveURL(/severity=Critical/);
    await page.getByText("Configure report", { exact: true }).click();
    await expect(page).toHaveURL(/reports.*severity=Critical/);
    await page.getByLabel("Report catalogue").selectOption("maintenance");
    await page.getByRole("button", { name: "Reset", exact: true }).click();
    await page.getByLabel(/Export supporting records/).check();
    await page.getByRole("button", { name: "Preview report" }).click();
    const table = page.getByRole("table", { name: "Authorized records" });
    const ids = await table.locator("tbody th").allTextContents();
    expect(ids.length).toBeGreaterThan(0);
    await page.getByLabel(/Confirm internal review/).check();
    await page.getByText("Generate CSV", { exact: true }).click();
    const result = page.waitForEvent("download");
    await page.getByText("Download CSV", { exact: true }).click();
    const lines = readFileSync(await (await result).path(), "utf8").split("\r\n");
    expect(lines.slice(1).map((line) => line.split('","')[1])).toEqual(ids);
    await nav(page, "Analytics");
    await page.locator(".in-explore a").first().click();
    await expect(page.locator(".au-facts")).toBeVisible();
    await page.goBack();
    await expect(page.locator(".in-centre")).toBeVisible();
    await enter(page, "coordinator");
    await nav(page, "Reports");
    await page.getByRole("button", { name: "Preview report" }).click();
    await expect(page.getByText(/Export unavailable/)).toBeVisible();
  });
  test("intelligence visual and geographic review", async ({ page }) => {
    test.setTimeout(250000);
    page.setDefaultTimeout(20000);
    await page.emulateMedia({ reducedMotion: "reduce" });
    const images: Record<number, string[]> = { 390: [], 1280: [] };
    async function inspect(title: string, axe: boolean) {
      await page.addStyleTag({ content: "nextjs-portal{display:none!important}" });
      for (const width of [320, 390, 768, 1024, 1440, 1280]) {
        await page.setViewportSize({ width, height: width < 768 ? 844 : 920 });
        await page.evaluate(async () => {
          await document.fonts.ready;
          window.scrollTo(0, 0);
          await new Promise(requestAnimationFrame);
        });
        expect
          .soft(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
            title + " at " + width,
          )
          .toBe(true);
        if (capture && images[width]) {
          if (title === "executive" || title === "geography") await page.waitForTimeout(340);
          const png = await page.screenshot({
            path: ["executive", "geography"].includes(title)
              ? "artifacts/intelligence-" + title + "-" + width + ".png"
              : undefined,
            animations: "disabled",
          });
          images[width].push(
            "<div><b>" +
              title +
              '</b><img src="data:image/png;base64,' +
              png.toString("base64") +
              '"></div>',
          );
        }
      }
      if (axe) await scan(page);
    }

    await enter(page, "portfolio");
    await nav(page, "Analytics");
    const domain = page.getByLabel("Analytical domain");
    for (const view of [
      "executive",
      "incidents",
      "maintenance",
      "assets",
      "inspections",
      "resources",
      "participation",
      "forecast",
      "decisions",
      "geography",
    ]) {
      await domain.selectOption(view);
      await expect(page).toHaveURL(new RegExp("view=" + view));
      if (view === "executive") await expect(page.locator(".au-chart svg")).toBeVisible();
      if (view === "forecast") await expect(page.getByText(/no trained model/)).toBeVisible();
      if (view === "geography") await expect(page.locator(".cw-map-dot").first()).toBeVisible();
      await inspect(view, ["executive", "maintenance", "forecast", "geography"].includes(view));
    }
    await page.getByLabel("Study boundaries").check();
    await page.getByLabel("Study road section").selectOption("0");
    await expect(page.getByText(/No verified road alignment/)).toBeVisible();
    await page.locator(".in-list button").first().click();
    await expect(page.locator(".in-list button").first()).toHaveAttribute("aria-pressed", "true");
    await expect(page.locator(".cw-map-dot[aria-pressed=true]")).toHaveCount(1);
    await page.getByText(/Measure and compare/).click();
    await page.getByRole("combobox", { name: "Selection", exact: true }).selectOption("Radius");
    await expect(page.getByLabel(/Radius from/)).toBeVisible();
    await nav(page, "Reports");
    await expect(page.getByRole("button", { name: "Preview report" })).toBeVisible();
    await inspect("configuration", true);
    await page.getByRole("button", { name: "Filters", exact: true }).click();
    await inspect("filters", false);
    await page.getByRole("button", { name: "Preview report" }).click();
    await page.getByRole("button", { name: "Filters", exact: true }).click();
    await expect(page.locator(".in-print")).toBeVisible();
    await inspect("preview", true);
    await enter(page, "scrutiny");
    await nav(page, "Analytics");
    await domain.selectOption("comparison");
    await expect(page.getByText("Compare portfolios")).toBeVisible();
    await inspect("comparison", true);
    await page.emulateMedia({ colorScheme: "dark" });
    await expect(page.locator("html")).toHaveAttribute("data-tone", "dark");
    await inspect("dark", false);
    for (const [identity, section, ref] of [
      ["manager", "Policies", "CFG-3"],
      ["custodian", "Review queue", "REV-306"],
      ["portfolio", "Assets", "AST-401"],
      ["surveyor", "Maintenance", "PRIOR-1"],
    ]) {
      await enter(page, identity);
      await nav(page, section);
      await page.getByLabel("Search records").fill(ref);
      await page.locator(".au-name").first().click();
      await expect(page.locator(".au-facts")).toBeVisible();
      await inspect(ref, true);
    }
    for (const width of [1280, 390])
      if (capture) {
        const mobile = width === 390;
        await page.setViewportSize({ width: mobile ? 1060 : 1360, height: 840 });
        const html =
          "<style>body{margin:8px;display:grid;gap:8px;grid-template-columns:repeat(" +
          (mobile ? 5 : 4) +
          ",1fr);background:#ddd;font:13px Arial}img{width:100%;display:block;margin-top:4px}</style>" +
          images[width].join("");
        await page.setContent(html);
        await page.screenshot({
          path: "artifacts/intelligence-" + (mobile ? "mobile" : "desktop") + ".png",
          fullPage: true,
        });
        expect(
          readFileSync("artifacts/intelligence-executive-" + width + ".png").length,
        ).toBeGreaterThan(2000);
      }
  });
}
