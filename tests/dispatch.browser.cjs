// Run with the isolated Django candidate listening locally and PORTFOLIO_DISPATCH_ENABLED=1.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const { performance } = require("node:perf_hooks");

const target = new URL(process.env.DISPATCH_TEST_ORIGIN ?? "http://127.0.0.1:8614");
assert.ok(
  ["localhost", "127.0.0.1", "[::1]"].includes(target.hostname) &&
  ["http:", "https:"].includes(target.protocol) && !target.username && !target.password,
  "Dispatch smoke only accepts a loopback HTTP(S) server",
);
const origin = target.origin;

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH ?? "/usr/bin/chromium",
    args: ["--no-sandbox", "--disable-dev-shm-usage"],
  });
  try {
    for (const width of [320, 390, 768, 1440]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      page.setDefaultTimeout(4000);
      const consoleErrors = [];
      const requested = [];
      page.on("pageerror", (error) => consoleErrors.push(String(error)));
      page.on("console", (message) => { if (message.type() === "error") consoleErrors.push(message.text()); });
      await page.route("**/*", (route) => {
        const url = new URL(route.request().url());
        requested.push(url);
        return url.origin === origin ? route.continue() : route.abort();
      });
      const start = () => page.locator('input[name="start"]:checked');
      const focused = () => page.evaluate(() => document.activeElement?.id || document.activeElement?.value);
      const verdict = page.locator("#verdict");
      const reasons = page.locator("#reasons");
      const response = await page.goto(origin + "/labs/dispatch/");
      assert.equal(response.status(), 200);
      await page.locator("#try").waitFor({ state: "visible" });
      await page.evaluate(() => document.fonts.ready);
      const layout = await page.evaluate(() => ({
        view: innerWidth, actual: document.documentElement.scrollWidth,
        controlsAt: document.querySelector(".choice").getBoundingClientRect().top,
        resultAt: document.querySelector(".decision").getBoundingClientRect().top,
        conditionsAt: document.querySelector(".rules").getBoundingClientRect().top,
      }));
      assert.ok(layout.actual <= layout.view, `${width}px has horizontal overflow`);
      if (width <= 740) {
        assert.ok(layout.controlsAt < layout.resultAt && layout.resultAt < layout.conditionsAt);
      }
      assert.match(await verdict.textContent(), /11:00 не подходит/);
      assert.match(await reasons.textContent(), /11:30/);
      const initialTimeline = await page.locator("#visit").getAttribute("x");

      await page.keyboard.press("Tab"); // Portfolio link.
      await page.keyboard.press("Tab"); // Checked radio.
      assert.equal(await focused(), "660");
      assert.equal(
        await start().evaluate((radio) => getComputedStyle(radio.nextElementSibling).outlineStyle),
        "solid",
      );
      await page.keyboard.press("ArrowRight");
      assert.equal(await focused(), "720");
      assert.match(await verdict.textContent(), /12:00 подходит/);
      assert.match(await reasons.textContent(), /45 мин/);
      assert.notEqual(await page.locator("#visit").getAttribute("x"), initialTimeline);
      await page.keyboard.press("ArrowRight");
      assert.equal(await focused(), "795");
      assert.equal(await reasons.locator("li").count(), 2);
      assert.match(await reasons.textContent(), /позже окончания окна/);
      assert.match(await reasons.textContent(), /опозданием на 30 мин/);

      await page.keyboard.press("Tab"); // Reset.
      assert.equal(await focused(), "reset");
      await page.keyboard.press("Tab"); // The collapsed alternate scenario.
      assert.equal(await page.evaluate(() => document.activeElement.tagName), "SUMMARY");
      await page.keyboard.press("Tab"); // Suggested time.
      assert.equal(await focused(), "try");
      await page.keyboard.press("Enter");
      assert.equal(await focused(), "720");
      assert.equal(await page.locator("#try").isVisible(), false);
      await page.keyboard.press("Tab");
      await page.keyboard.press("Space");
      assert.equal(await focused(), "660");
      assert.equal(await page.locator("#visit").getAttribute("x"), initialTimeline);
      assert.match(await verdict.textContent(), /11:00 не подходит/);

      if (width === 390) {
        await page.locator("#scenario summary").focus();
        await page.keyboard.press("Enter");
        await page.keyboard.press("Tab");
        assert.equal(await focused(), "short-window");
        await page.keyboard.press("Space");
        assert.match(await page.locator("#feasible").textContent(), /не раньше 11:30.*не позже 11:15/);
        assert.match(await page.locator("#customer-window").textContent(), /12:45/);
        assert.equal(await page.locator("#try").isVisible(), false);
        await page.keyboard.press("Space");
        assert.match(await page.locator("#feasible").textContent(), /с 11:30 до 12:30/);
        assert.equal(await page.locator("#try").isVisible(), true);
        await page.locator('label:has(input[value="795"])').click();
        assert.equal(await start().getAttribute("value"), "795");
        await page.getByRole("button", { name: "Выбрать 12:00" }).click();
        assert.equal(await start().getAttribute("value"), "720");
      }
      assert.ok(requested.every((url) => url.origin === origin && !url.pathname.startsWith("/api/")));
      assert.deepEqual(consoleErrors, []);
      assert.equal(new URL(page.url()).pathname, "/labs/dispatch/");
      await page.close();
      console.log(`PASS ${width}px • keyboard • focus • results • no external/API traffic`);
    }

    const fallback = await browser.newPage({ javaScriptEnabled: false });
    await fallback.goto(origin + "/labs/dispatch/");
    assert.equal(await fallback.locator('input[value="660"]').isDisabled(), true);
    assert.equal(await fallback.locator("noscript .end-note").isVisible(), true);
    assert.match(await fallback.locator("#verdict").textContent(), /11:00 не подходит/);
    console.log("PASS no JavaScript • readable example only");
    const walkthrough = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await walkthrough.goto(origin + "/labs/dispatch/");
    await walkthrough.getByRole("button", { name: "Выбрать 12:00" }).waitFor();
    const start = performance.now();
    // Internal walkthrough, not blind usability research. Use only visible wording.
    await walkthrough.getByText("13:15", { exact: true }).click();
    for (const reason of [/на 45 мин позже окончания окна/, /опозданием на 30 мин/]) {
      assert.equal(await walkthrough.getByText(reason).isVisible(), true);
    }
    await walkthrough.getByRole("button", { name: "Выбрать 12:00" }).click();
    assert.equal(await walkthrough.getByText("12:00 подходит", { exact: true }).isVisible(), true);
    assert.equal(await walkthrough.getByText("До следующего выезда останется 45 мин.", { exact: true }).isVisible(), true);
    const elapsed = (performance.now() - start) / 1000;
    assert.ok(elapsed < 40, `Scripted walkthrough took ${elapsed}s`);
    console.log(`PASS 390px • scripted 40-second task: verified both 13:15 conflicts and selected 12:00 in ${elapsed.toFixed(2)}s (not a human usability result)`);

    if (process.env.DISPATCH_CHECK_R2 === "1") {
      const release = await browser.newPage({ extraHTTPHeaders: { "Accept-Language": "es-MX,ru;q=0.5" } });
      await release.route("**/*", (route) =>
        new URL(route.request().url()).origin === origin ? route.continue() : route.abort(),
      );
      await release.goto(origin + "/");
      assert.equal(new URL(release.url()).pathname, "/es/");
      assert.equal(await release.locator("html").getAttribute("lang"), "es");
      assert.equal(await release.locator("a[href='/labs/dispatch/']").count(), 0);
      for (const [slug, demo] of [
        ["meatbot-production-crm", "demo-meatbot"],
        ["priceflow-ai", "demo-priceflow"],
      ]) {
        await release.goto(`${origin}/en/projects/${slug}/`);
        assert.equal(await release.locator("html").getAttribute("lang"), "en");
        assert.equal(await release.locator(`#${demo}`).count(), 1);
        assert.equal(await release.locator("a[href='/labs/dispatch/']").count(), 0);
      }
      console.log("PASS R2 • Spanish negotiated home and both English demos stay available");
    }
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
