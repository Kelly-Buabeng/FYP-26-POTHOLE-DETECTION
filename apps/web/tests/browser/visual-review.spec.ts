import { test, expect } from "@playwright/test";
if (process.env.DESIGN_REVIEW === "true" && process.env.FOUNDATION_PRODUCTION !== "true") {
  test("capture design review sheets", async ({ page, context }) => {
    test.setTimeout(180000);
    for (const mobile of [false, true]) {
      const width = mobile ? 390 : 1440;
      const height = mobile ? 844 : 960;
      await page.emulateMedia({ colorScheme: "light" });
      const cards: string[] = [];
      await page.setViewportSize({ width, height });
      async function capture(title: string) {
        await page.evaluate(async () => {
          await document.fonts.ready;
          const tabs = document.querySelector<HTMLElement>(".catalogue .rw-tabs");
          const target = tabs ? tabs.offsetTop - 8 : 0;
          const available = document.documentElement.scrollHeight - innerHeight;
          window.scrollTo(0, available >= target ? target : 0);
        });
        await page.addStyleTag({ content: "nextjs-portal{display:none!important}" });
        const png = await page.screenshot({ animations: "disabled" });
        cards.push(
          "<div><b>" +
            title +
            '</b><img src="data:image/png;base64,' +
            png.toString("base64") +
            '"></div>',
        );
      }
      await page.goto("/");
      await expect(page.getByRole("heading", { name: /Report a road issue/ })).toBeVisible();
      await capture("Public shell");
      await page.goto("/auth/sign-in");
      await expect(page.getByText("Development tools")).toBeVisible();
      await capture("Authentication shell");
      for (const persona of ["citizen", "officer"]) {
        if (persona === "officer") await page.goto("/authority/auth/sign-in");
        await page.getByText("Development tools", { exact: true }).click();
        await page.locator("#persona").selectOption(persona);
        await page.getByRole("button", { name: "Use mock identity" }).click();
        await expect(
          page.getByText(persona === "citizen" ? /Good morning/ : /Synthetic blocked drain/),
        ).toBeVisible();
        await capture(persona === "citizen" ? "Citizen shell" : "Authority shell");
      }
      await page.goto("/design-system");
      for (const tab of ["Reporting", "Operations", "Analytics", "Map"]) {
        await page.emulateMedia({ colorScheme: tab === "Map" ? "dark" : "light" });
        await page.getByRole("tab", { name: tab, exact: true }).click();
        await expect(page.locator("html")).toHaveAttribute(
          "data-tone",
          tab === "Map" ? "dark" : "light",
        );
        await page.mouse.move(0, 0);
        await capture(tab);
      }
      const sheet = await context.newPage();
      await sheet.setViewportSize({ width: mobile ? 1480 : 1560, height: 900 });
      await sheet.setContent(
        "<style>body{font:15px Arial;background:#ededee;color:#111;display:grid;gap:18px;grid-template-columns:repeat(" +
          (mobile ? 4 : 2) +
          ",1fr);margin:22px}img{display:block;width:100%;margin-top:8px}</style>" +
          cards.join(""),
      );
      await sheet.screenshot({
        path: "artifacts/design-" + (mobile ? "mobile" : "desktop") + ".png",
        fullPage: true,
      });
      await sheet.close();
    }
  });
}
