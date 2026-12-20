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
test("supporting photography stays in the introduction and policy pages stay textual", async ({
  page,
}) => {
  test.setTimeout(120000);
  for (const width of [1280, 390]) {
    await page.setViewportSize({ width, height: 840 });
    for (const name of ["about", "how-it-works", "help", "partnerships", "contact", "impact"]) {
      await page.goto("/" + name);
      const photo = page.locator(".story-intro>p + figure img");
      await photo.evaluate((img: HTMLImageElement) => img.decode());
      await expect(photo).toHaveAttribute("alt", /.+/);
      await expect(page.locator(".story-photo a")).toHaveCount(2);
      const [pic, intro, body] = await Promise.all(
        [photo, page.locator(".story-intro"), page.locator(".story-body")].map((l) =>
          l.boundingBox(),
        ),
      );
      expect(pic!.x + pic!.width).toBeLessThanOrEqual(intro!.x + intro!.width + 1);
      if (width === 1280) {
        expect(body!.x).toBeGreaterThan(pic!.x + pic!.width);
        expect(body!.y).toBeCloseTo(intro!.y, 0);
      } else expect(body!.y).toBeGreaterThan(pic!.y + pic!.height);
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      ).toBeTruthy();
    }
  }
  for (const name of ["terms", "privacy", "accessibility"]) {
    await page.goto("/" + name);
    await expect(page.locator(".story-photo")).toHaveCount(0);
  }
});
test("direct access never exposes protected office data", async ({ page }) => {
  test.setTimeout(90000);
  for (const url of [
    "incidents/incident-drain",
    "maps",
    "management/users",
    "verification/REV-301",
    "maintenance/WO-151",
  ]) {
    await page.goto("/authority/" + url);
    await expect(page.getByRole("heading", { name: "Access restricted" })).toBeVisible({
      timeout: 20000,
    });
    await expect(page.getByText(/Coastal office|Surface team|Daily intake/)).toHaveCount(0);
  }
});
if (!production) {
  test("coordinator drilldown, decision review, office search and keyboard recovery", async ({
    page,
  }) => {
    test.setTimeout(90000);
    page.setDefaultTimeout(15000);
    await enter(page, "coordinator");
    await page.getByRole("button", { name: "Filters" }).click();
    await page.getByLabel("Intake period").selectOption("3");
    await page.getByRole("button", { name: "Search", exact: true }).click();
    await page.getByLabel("Office search").fill("INC-219");
    await page.getByRole("dialog").getByRole("link").first().click();
    await expect(page.locator("main h1")).toBeVisible();
    await page.getByRole("combobox", { name: "Action", exact: true }).selectOption("Acknowledge");
    await page.getByPlaceholder("Use fictional information only.").fill("Accepted by duty officer");
    await page.getByText("Review decision", { exact: true }).click();
    await expect(page.getByText("Confirm decision")).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.getByText(/Acknowledge recorded/)).toBeVisible();
    await expect(page.getByText("Accepted by duty officer", { exact: false })).toBeVisible();
    await page.setViewportSize({ width: 390, height: 844 });
    await page.getByLabel("Open navigation").click();
    await page.keyboard.press("Escape");
    await expect(page.getByLabel("Open navigation")).toBeFocused();
    await nav(page, "Incident map");
    await expect(page.locator(".cw-map-dot").first()).toBeVisible({ timeout: 20000 });
    await page.locator(".au-locations button").first().click();
    await expect(page.getByRole("dialog")).toBeVisible();
    await page.keyboard.press("Escape");
  });
  test("authority layouts, records, charts, controls and review capture", async ({ page }) => {
    test.setTimeout(320000);
    page.setDefaultTimeout(20000);
    const sets: [string, string[]][] = [
      ["coordinator", ["Overview", "Incidents", "Incident map", "Inspections"]],
      ["planner", ["Maintenance", "Schedule", "Assets", "Resources"]],
      ["reviewer", ["Review queue"]],
      ["manager", ["Organisations", "Users and access", "Policies", "Communications"]],
      ["platform", ["Platform"]],
      ["region", ["Governance", "Audit history"]],
    ];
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
          if (title === "Overview" || title === "Incident map") await page.waitForTimeout(340);
          const png = await page.screenshot({
            path:
              title === "Overview" ? "artifacts/authority-dashboard-" + width + ".png" : undefined,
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
    for (const [persona, tabs] of sets) {
      await enter(page, persona);
      for (const tab of tabs) {
        if (tab !== "Overview") await nav(page, tab);
        if (tab === "Overview")
          await expect(page.locator(".au-chart svg")).toBeVisible({ timeout: 20000 });
        else if (tab === "Incident map")
          await expect(page.locator(".cw-map-dot").first()).toBeVisible({ timeout: 20000 });
        else if (tab !== "Audit history")
          await expect(page.locator(".au-name").first()).toBeVisible({ timeout: 15000 });
        await inspect(
          tab,
          [
            "Overview",
            "Maintenance",
            "Incident map",
            "Review queue",
            "Users and access",
            "Policies",
            "Governance",
          ].includes(tab),
        );
        if (["Incidents", "Review queue", "Maintenance", "Policies"].includes(tab)) {
          await page.locator(".au-name").first().click();
          await expect(page.locator(".au-facts")).toBeVisible();
          await inspect(tab + " detail", true);
        }
      }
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
          path: "artifacts/authority-" + (mobile ? "mobile" : "desktop") + ".png",
          fullPage: true,
        });
        expect(
          readFileSync("artifacts/authority-dashboard-" + width + ".png").length,
        ).toBeGreaterThan(2000);
      }
  });
}
if (!production)
  test("citizen submission reaches review, routing and citizen notification in one tab", async ({
    page,
  }) => {
    test.setTimeout(85000);
    page.setDefaultTimeout(11000);
    async function switchTo(name: string) {
      await expect(page.locator("#persona")).toBeAttached();
      await page.getByText("Development tools", { exact: true }).click();
      await page.locator("#persona").selectOption(name);
      await page.getByText("Use mock identity").click();
      await expect(page.locator("main h1")).toContainText(/overview|Good morning/i);
    }
    async function change(name: string) {
      await page.getByText("Development scenarios", { exact: true }).click();
      await page.getByText("Switch identity", { exact: true }).click();
      await switchTo(name);
    }
    async function decision(action: string) {
      await page.getByRole("combobox", { name: "Action", exact: true }).selectOption(action);
      await page
        .getByPlaceholder("Use fictional information only.")
        .fill("Reviewed demonstration record");
      await page.getByText("Review decision", { exact: true }).click();
      await page.getByText("Confirm decision", { exact: true }).click();
      await expect(page.getByText(action + " recorded", { exact: false })).toBeVisible();
    }
    await page.goto("/auth/sign-in");
    await switchTo("citizen");
    await page
      .getByRole("navigation", { name: "Citizen navigation" })
      .getByRole("link", { name: "Report", exact: true })
      .click();
    await page.getByRole("button", { name: /Road surface defects/ }).click();
    await page.getByLabel("Type of issue").selectOption({ label: "Potholes" });
    await page.getByPlaceholder("Road or landmark").fill("Demonstration Avenue");
    await page.getByLabel(/checked this location/).check();
    await page.getByText("Review report", { exact: true }).click();
    await page.getByRole("button", { name: "Submit report" }).click();
    const ref = await page.locator("code").innerText();
    await page.getByText("Development scenarios", { exact: true }).click();
    await page.locator('footer a[href="/auth/sign-in"]').click();
    await switchTo("reviewer");
    await nav(page, "Review queue");
    await page.getByLabel("Search records").fill(ref);
    await page.locator(".au-name").filter({ hasText: ref }).click();
    await decision("Verify report");
    await decision("Approve new incident");
    await change("coordinator");
    await nav(page, "Incidents");
    await page.getByLabel("Search records").fill("Demonstration Avenue");
    await page.locator(".au-name").first().click();
    await decision("Run routing simulation");
    await decision("Acknowledge");
    await change("citizen");
    await page.getByRole("link", { name: /Notifications,/ }).click();
    await expect(page.getByText(ref + " · Acknowledged")).toBeVisible();
  });
