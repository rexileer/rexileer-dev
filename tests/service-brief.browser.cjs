const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const origin = new URL(process.env.BRIEF_PREVIEW_ORIGIN ?? "http://127.0.0.1:8642");
assert.ok(["localhost", "127.0.0.1", "[::1]"].includes(origin.hostname));
assert.equal(origin.protocol, "http:");

(async () => {
  const b = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH ?? "/tmp/chromium",
    args: ["--no-sandbox", "--disable-dev-shm-usage"],
  });
  const matrix = [
    { path: "/services/", lang: "ru", width: 320, js: true },
    { path: "/services/telegram-bots/", lang: "ru", width: 320, js: true, colors: "active" },
    { path: "/en/services/ai-rag/", lang: "en", width: 390, js: true },
    { path: "/en/services/python-backend/", lang: "en", width: 1280, js: true },
    { path: "/services/parsers-automation/", lang: "ru", width: 320, js: false },
    { path: "/en/services/", lang: "en", width: 390, js: false },
    { path: "/services/telegram-bots/", lang: "ru", width: 568, height: 320, js: true },
    { path: "/en/services/ai-rag/", lang: "en", width: 568, height: 320, js: true },
  ];
  try {
    for (const {path, lang, width, height = 740, js, colors = "none"} of matrix) {
      const p = await b.newPage({
        viewport: {width, height},
        javaScriptEnabled: js,
        reducedMotion: "reduce",
        forcedColors: colors,
        extraHTTPHeaders: { "X-Rexileer-Analytics": "exclude" },
      });
      p.setDefaultTimeout(4500);
      const requests = [];
      const denied = [];
      const errors = [];
      const popups = [];
      p.on("pageerror", e => errors.push(String(e)));
      p.on("popup", popup => { popups.push(popup.url()); void popup.close(); });
      await p.route("**/*", route => {
        const request = route.request();
        const url = new URL(request.url());
        if (["image","media"].includes(request.resourceType())) return route.abort();
        if (url.origin === origin.origin && request.method() === "GET" && !url.pathname.startsWith("/api/")) {
          requests.push(url.pathname);
          return route.continue();
        }
        denied.push(url.pathname);
        return route.abort();
      });
      assert.equal((await p.goto(origin.origin + path, {waitUntil:"networkidle"})).status(), 200);
      const entry = p.locator("a.service-brief-link");
      const target = p.locator("#contact");
      const brief = target.locator(".service-brief");
      assert.equal(await entry.count(), 1);
      const before = requests.length;
      await entry.focus();
      await Promise.all([
        p.waitForURL(origin.origin + path + "#contact"),
        p.keyboard.press("Enter"),
      ]);
      assert.equal(new URL(p.url()).hash, "#contact");
      assert.equal(new URL(p.url()).pathname, path);
      assert.equal(await p.evaluate(() => document.activeElement.id), "contact");
      assert.equal(await brief.isVisible(), true);
      assert.equal(await brief.locator("li").count(), 2);
      assert.match(await brief.textContent(), lang === "ru" ? /достаточно описания.*не присылайте/is : /description is enough.*leave out passwords/is);
      assert.equal(await brief.locator("input, textarea, form, a").count(), 0);
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
      if (height === 320) {
        const bounds = await brief.evaluate(el => ({
          title: document.querySelector("#contact-title").getBoundingClientRect().top,
          header: document.querySelector(".site-header").getBoundingClientRect().bottom,
          safety: el.querySelector("p").getBoundingClientRect().bottom,
          height: innerHeight,
        }));
        assert.ok(bounds.title >= bounds.header && bounds.safety <= bounds.height, JSON.stringify(bounds));
      }
      assert.equal(await target.locator('a[href^="mailto:"]').count(), 1);
      assert.equal(await target.locator('a[href^="https://t.me/"]').count(), 1);
      // Verify an ordinary Tab can reach the retained channels without opening them.
      await p.keyboard.press("Tab");
      assert.equal(await p.evaluate(() => document.activeElement.getAttribute("href")), "https://t.me/rexileer");
      assert.deepEqual(requests.slice(before), []);
      assert.deepEqual(popups, []);
      assert.deepEqual(denied, []);
      assert.deepEqual(errors, []);
      console.log(`PASS ${lang} ${width}×${height} ${path} JS=${js} colors=${colors}: local brief, optional channels, no request`);
      await p.close();
    }
  } finally { await b.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
