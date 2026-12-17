import { test, expect } from "@playwright/test";
if (process.env.PUBLIC_REVIEW === "true" && process.env.FOUNDATION_PRODUCTION !== "true") {
  test("capture local website and account studies", async ({ page, context }) => {
    test.setTimeout(160000);
    for (const width of [1280, 390, 768, 1440]) {
      const mobile = width === 390;
      await page.setViewportSize({ width, height: mobile ? 844 : 900 });
      const cards: string[] = [];
      for (const path of [
        "/",
        "/how-it-works",
        "/help",
        "/contact",
        "/auth/sign-in",
        "/authority/auth/sign-in",
      ]) {
        if ((width === 768 || width === 1440) && path !== "/") continue;
        await page.emulateMedia({
          colorScheme: path === "/help" || path === "/authority/auth/sign-in" ? "dark" : "light",
        });
        await page.goto(path);
        await expect(page.locator("main h1")).toBeVisible();
        if (path === "/")
          await page.locator("figure img").evaluate((img: HTMLImageElement) => img.decode());
        if (path.includes("sign-in") || path === "/contact")
          await expect(
            page.locator("main form").first().locator("button[type=submit]"),
          ).toBeEnabled();
        await page.addStyleTag({ content: "nextjs-portal{display:none!important}" });
        await page.evaluate(() => document.fonts.ready);
        const png = await page.screenshot({
          animations: "disabled",
          path: path === "/" ? "artifacts/home-" + width + ".png" : undefined,
        });
        cards.push(
          "<div><b>" +
            path +
            '</b><img src="data:image/png;base64,' +
            png.toString("base64") +
            '"></div>',
        );
      }
      if (cards.length < 2) continue;
      const sheet = await context.newPage();
      await sheet.setViewportSize({ width: mobile ? 820 : 1120, height: 800 });
      await sheet.setContent(
        "<style>body{font:13px Arial;margin:12px;display:grid;grid-template-columns:repeat(" +
          (mobile ? 3 : 2) +
          ",1fr);gap:14px;background:#ddd}img{display:block;width:100%;margin-top:6px}</style>" +
          cards.join(""),
      );
      await sheet.screenshot({
        path: "artifacts/public-auth-" + (mobile ? "mobile" : "desktop") + ".png",
        fullPage: true,
      });
      await sheet.close();
    }
  });
}
