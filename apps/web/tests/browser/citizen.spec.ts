import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
const production = process.env.FOUNDATION_PRODUCTION === "true";
const capture = process.env.CITIZEN_REVIEW === "true";
async function enter(page: Page) {
  await page.goto("/auth/sign-in");
  await expect(page.locator("#persona")).toBeAttached();
  if (!(await page.locator("#persona").isVisible()))
    await page.getByText("Development tools", { exact: true }).click();
  await expect(page.locator("#persona")).toHaveValue("citizen");
  await page.getByRole("button", { name: "Use mock identity" }).click();
  await expect(page.getByRole("heading", { name: /Good morning/ })).toBeVisible();
}
async function nav(page: Page, name: string) {
  await page
    .getByRole("navigation", { name: "Citizen navigation" })
    .getByRole("link", { name, exact: true })
    .click();
}
async function button(page: Page, name: string) {
  await page.getByRole("button", { name, exact: true }).click();
}
async function issue(page: Page) {
  await nav(page, "Report");
  await page.getByRole("button", { name: /Road surface defects/ }).click();
  await page.getByLabel("Type of issue").selectOption({ label: "Potholes" });
  await page.getByPlaceholder("Road or landmark").fill("Castle Road");
  await page.getByLabel(/checked this location/).check();
}
async function scan(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map((v) => [v.id, v.nodes.map((n) => n.target)])).toEqual([]);
}
test("protected citizen paths disclose no records to guests", async ({ page }) => {
  test.setTimeout(90000);
  for (const path of [
    "report",
    "reports",
    "reports/report-one",
    "explore/incidents/castle",
    "notifications",
    "account",
  ]) {
    await page.goto("/citizen/" + path);
    await expect(page.getByRole("heading", { name: "Access restricted" })).toBeVisible({
      timeout: 20000,
    });
    await expect(page.getByText(/Castle Road|RW-2026|Development scenarios/)).toHaveCount(0);
  }
});
if (!production) {
  test("registration handoff, review, receipt, own evidence and feedback", async ({ page }) => {
    test.setTimeout(90000);
    await enter(page);
    await issue(page);
    await button(page, "Review report");
    await button(page, "Back");
    await expect(page.getByPlaceholder("Road or landmark")).toHaveValue("Castle Road");
    await button(page, "Review report");
    await page.getByLabel(/Confirm Pothole/).check();
    await button(page, "Submit report");
    await expect(page.locator("code")).toHaveText(/^RW-/);
    await page.getByText("Track report").click();
    await expect(page.getByText("Report history")).toBeVisible();
    await page
      .locator("input[type=file]")
      .first()
      .setInputFiles({
        name: "sample.png",
        mimeType: "image/png",
        buffer: await page.screenshot(),
      });
    await button(page, "Send for review");
    await expect(page.getByText(/Additional evidence recorded/)).toBeVisible();
    await page.getByLabel("Request or observation").selectOption("Repair feedback");
    await page.getByLabel("Details for the reviewer").fill("Still uneven");
    await button(page, "Send for review");
    await expect(page.getByText(/Repair feedback recorded/)).toBeVisible();
    await nav(page, "My reports");
    await page.getByLabel("Report status").selectOption("Rejected");
    await page.getByText(/RW-2026-1278/).click();
    await page.getByLabel("Request or observation").selectOption("Moderation appeal");
    await page.getByLabel("Details for the reviewer").fill("Additional location context");
    await button(page, "Send for review");
    await expect(page.getByText(/Moderation appeal recorded/)).toBeVisible();
  });
  test("permission denial, correction, evidence preparation, AI fallback and RW22", async ({
    page,
  }) => {
    test.setTimeout(70000);
    await page.addInitScript(() =>
      Object.defineProperty(navigator, "geolocation", {
        value: {
          getCurrentPosition: (_: unknown, reject: (e: { code: number }) => void) =>
            reject({ code: 1 }),
        },
      }),
    );
    await enter(page);
    await issue(page);
    await button(page, "Use current location");
    await expect(page.getByText(/Location permission denied/)).toBeVisible();
    await page.getByText("Adjust location and landmarks").click();
    await page.getByLabel("Latitude").fill("999");
    await button(page, "Review report");
    await expect(page.getByText(/between −90/)).toBeVisible();
    await page.getByLabel("Latitude").fill("5.56");
    await page.getByLabel("Longitude").fill("-0.18");
    await expect(page.getByLabel(/checked this location/)).not.toBeChecked();
    const input = page.locator("input[type=file]").first();
    await input.setInputFiles({
      name: "bad.pdf",
      mimeType: "application/pdf",
      buffer: Buffer.from("test"),
    });
    await expect(page.getByText(/non-empty JPEG/)).toBeVisible();
    await input.setInputFiles({
      name: "sample.png",
      mimeType: "image/png",
      buffer: await page.screenshot(),
    });
    await expect(page.getByText(/Possible pothole/)).toBeVisible();
    await page.getByLabel(/Pothole assistant/).selectOption("Unavailable");
    await expect(page.getByText(/Continue manually/)).toBeVisible();
    await expect(page.locator(".rw-preview")).toBeVisible();
    await button(page, "Remove photo 1");
    await expect(page.getByText(/Pothole assistant/)).toHaveCount(0);
    await page.getByLabel("Category", { exact: true }).selectOption("RW22");
    await page.getByLabel(/checked this location/).check();
    await button(page, "Review report");
    await expect(page.getByText(/Describe the unlisted/)).toBeVisible();
  });
  test("draft recovery, queue, retry and selection isolation", async ({ page }) => {
    test.setTimeout(70000);
    await enter(page);
    await issue(page);
    await button(page, "Save and exit");
    await page.getByText("Continue draft").click();
    await expect(page.getByPlaceholder("Road or landmark")).toHaveValue("Castle Road");
    await button(page, "Review report");
    await page.getByLabel("This is a different issue").check();
    await page.getByText("Development scenarios").click();
    await button(page, "Simulate offline");
    await button(page, "Queue report");
    await expect(page.getByText("Waiting to send")).toBeVisible();
    await expect(page.locator("code")).toHaveCount(0);
    await page.getByText("View queue").click();
    await button(page, "Reconnect");
    await button(page, "Retry now");
    await expect(page.getByText("No saved drafts", { exact: false })).toBeVisible();
    await expect(page.getByText(/5 of 5 submitted/)).toBeVisible();
  });
  test("exploration, saved locations, notifications and preferences", async ({ page }) => {
    test.setTimeout(90000);
    await enter(page);
    await nav(page, "Explore");
    await expect(page.locator(".cw-map-dot").first()).toBeVisible({ timeout: 20000 });
    await page.getByRole("button", { name: /Show Blocked gutter/ }).click();
    await expect(page.getByText("Incident details")).toBeVisible();
    await page
      .locator(".cw-results")
      .getByRole("button", { name: /Pothole.*Castle Road/ })
      .click();
    await expect(page.getByRole("button", { name: /Show Pothole/ })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    await page.getByText("Incident details").click();
    await button(page, "Unfollow issue");
    await expect(page.getByText("Follow issue")).toBeVisible();
    await page.getByRole("link", { name: /Notifications,/ }).click();
    await page
      .getByRole("button", { name: /Mark read/ })
      .first()
      .click();
    await expect(page.getByRole("button", { name: /Mark unread/ })).toHaveCount(1);
    await nav(page, "Account");
    await page.getByLabel("Display name").fill("Akua");
    await button(page, "Save profile");
    await page.getByLabel(/Start Explore/).click();
    await expect(page.getByLabel(/Start Explore/)).toBeChecked();
    await nav(page, "Overview");
    await expect(page.getByRole("heading", { name: "Good morning, Akua" })).toBeVisible();
    await nav(page, "Explore");
    await expect(page.getByLabel("Show map")).not.toBeChecked();
    await page.getByText(/Filters and saved areas/).click();
    await page.getByLabel("Area", { exact: true }).selectOption("Airport");
    await button(page, "Save area");
    await expect(page.getByText("Remove saved area")).toBeVisible();
    await nav(page, "Account");
    await button(page, "Request deletion");
    await expect(page.getByRole("alertdialog")).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(page.getByText(/Deletion request pending/)).toHaveCount(0);
    await button(page, "Request export");
    await button(page, "Record request");
    await expect(page.getByText(/Export request pending/)).toBeVisible();
  });
  test("submission conflicts, retries and a protected incident return", async ({ page }) => {
    test.setTimeout(90000);
    await enter(page);
    await issue(page);
    await button(page, "Review report");
    await page.getByLabel(/Unsure ·/).check();
    await page.getByText("Development scenarios").click();
    const scenario = page.getByLabel("Service scenario");
    await scenario.selectOption("conflict");
    await button(page, "Submit report");
    await expect(page.getByText(/Conflict. Review/)).toBeVisible();
    await expect(page.locator("code")).toHaveCount(0);
    await scenario.selectOption("normal");
    await button(page, "Retry submission");
    await expect(page.locator("code")).toBeVisible();
    await page.goto("/citizen/explore/incidents/castle");
    await page.getByText("Access verification").click();
    await page.locator("#email").fill("ama@example.test");
    await page.locator("#password").fill("preview-road");
    await button(page, "Sign in");
    await expect(page.getByRole("heading", { name: "Pothole" })).toBeVisible();
  });
  test("citizen layouts, accessible alternatives and keyboard focus", async ({ page }) => {
    test.setTimeout(180000);
    await enter(page);
    async function fit() {
      for (const width of [320, 390, 768, 1024, 1280, 1440]) {
        await page.setViewportSize({ width, height: 860 });
        expect(
          await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          page.url() + " " + width,
        ).toBe(true);
      }
    }
    await fit();
    await scan(page);
    await nav(page, "Report");
    await expect(page.locator(".cw-select")).toHaveCount(22);
    await fit();
    await scan(page);
    await page.getByRole("button", { name: /Road surface defects/ }).click();
    await expect(page.locator("h1")).toBeFocused();
    await fit();
    await scan(page);
    await nav(page, "My reports");
    await page.getByText(/RW-2026-1281/).click();
    await expect(page.getByText("Report history")).toBeVisible();
    await fit();
    await scan(page);
    await nav(page, "Explore");
    await expect(page.locator(".cw-results")).toBeVisible();
    await fit();
    await scan(page);
    await page.setViewportSize({ width: 390, height: 844 });
    await button(page, "View location list");
    await expect(page.getByRole("dialog")).toBeVisible();
    await page.keyboard.press("Escape");
    await page.getByRole("link", { name: /Notifications,/ }).click();
    await expect(page.getByLabel("Notification filter")).toBeVisible();
    await fit();
    await scan(page);
    await nav(page, "Account");
    await expect(page.getByLabel("Display name")).toBeVisible();
    await fit();
    await scan(page);
  });
}
if (!production && capture) {
  test("citizen review sheets", async ({ page, context }) => {
    test.setTimeout(180000);
    for (const width of [1280, 390]) {
      const mobile = width === 390;
      await page.setViewportSize({ width, height: mobile ? 844 : 960 });
      const cards: string[] = [];
      async function shot(name: string) {
        await page.addStyleTag({ content: "nextjs-portal{display:none!important}" });
        await page.evaluate(async () => {
          await document.fonts.ready;
          window.scrollTo(0, 0);
        });
        const png = await page.screenshot({
          path: "artifacts/citizen-" + width + "-" + name + ".png",
          animations: "disabled",
        });
        cards.push(
          "<div><b>" +
            name +
            '</b><img src="data:image/png;base64,' +
            png.toString("base64") +
            '"></div>',
        );
      }
      await enter(page);
      await shot("Overview");
      await nav(page, "Report");
      await expect(page.locator(".cw-select")).toHaveCount(22);
      await shot("Issues");
      await issue(page);
      await shot("Details");
      await page.getByText("Adjust location and landmarks").click();
      await button(page, "Adjust on a synthetic map");
      await expect(page.getByRole("button", { name: "Zoom in" })).toBeVisible({ timeout: 20000 });
      await page.locator(".maplibregl-canvas").click({ position: { x: 142, y: 142 } });
      await expect(page.getByLabel("Latitude")).not.toHaveValue("");
      await page.getByLabel(/checked this location/).check();
      await page.locator(".rw-map").scrollIntoViewIfNeeded();
      await page.screenshot({ path: "artifacts/citizen-" + width + "-Location.png" });
      await page
        .locator("input[type=file]")
        .first()
        .setInputFiles({
          name: "test.png",
          mimeType: "image/png",
          buffer: await page.screenshot(),
        });
      await expect(page.getByText(/Possible pothole/)).toBeVisible();
      await page.getByText(/Possible pothole/).scrollIntoViewIfNeeded();
      await page.screenshot({ path: "artifacts/citizen-" + width + "-Evidence.png" });

      await button(page, "Review report");
      await page.getByLabel(/Confirm Pothole/).check();
      await shot("Match");
      await button(page, "Submit report");
      await expect(page.locator("code")).toBeVisible();
      await shot("Receipt");
      await nav(page, "My reports");
      await expect(page.getByText(/RW-2026-1281/)).toBeVisible();
      await shot("Register");
      await page.getByText(/RW-2026-1281/).click();
      await expect(page.getByText("Report history")).toBeVisible();
      await shot("History");
      await nav(page, "Explore");
      await expect(page.locator(".cw-results")).toBeVisible();
      await page.locator(".cw-map-dot").first().waitFor({ timeout: 20000 });
      await shot("Explore");
      await page.getByRole("link", { name: /Notifications,/ }).click();
      await expect(page.getByLabel("Notification filter")).toBeVisible();
      await shot("Notifications");
      await nav(page, "Account");
      await expect(page.getByLabel("Display name")).toBeVisible();
      await shot("Account");
      const sheet = await context.newPage();
      await sheet.setViewportSize({ width: mobile ? 1130 : 1080, height: 720 });
      await sheet.setContent(
        "<style>body{font:12px Arial;margin:12px;display:grid;grid-template-columns:repeat(" +
          (mobile ? 5 : 2) +
          ",1fr);gap:14px;background:#ddd}img{display:block;width:100%;margin-top:6px}</style>" +
          cards.join(""),
      );
      await sheet.screenshot({
        path: "artifacts/citizen-" + (mobile ? "mobile" : "desktop") + ".png",
        fullPage: true,
      });
      await sheet.close();
    }
  });
}
