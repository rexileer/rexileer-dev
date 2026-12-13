import test from "node:test";
import assert from "node:assert/strict";
import { initLanguageSuggestion, sameOriginUrl } from "../site/assets/js/language-suggestion-v1.mjs";

const ORIGIN = "https://rexileer.test";
const BASE = `${ORIGIN}/ru/projects/priceflow-ai/`;
const STORE = "rexileer.language";
const DISMISSED = "rexileer.language.dismissed";
const links = {
  ru: { url: "/?lang=ru", label: "Русский" },
  en: { url: "/en/projects/priceflow-ai/", label: "English" },
  es: { url: "/es/projects/priceflow-ai/", label: "Español" },
  de: { url: "/de/projects/priceflow-ai/", label: "Deutsch" },
  "pt-br": { url: "/pt-br/projects/priceflow-ai/", label: "Português" },
  "zh-hans": { url: "/zh-hans/projects/priceflow-ai/", label: "简体中文" },
};

function element(dataset = {}) {
  const listeners = new Map();
  return {
    hidden: true, textContent: "", href: "", dataset,
    addEventListener(type, cb) { listeners.set(type, cb); },
    click() {
      const event = {
        defaultPrevented: false,
        preventDefault() { this.defaultPrevented = true; },
      };
      listeners.get("click")?.(event);
      return event;
    },
  };
}

function makeStorage(map) {
  return {
    setItem(key, value) { map.set(key, value); },
    getItem(key) { return map.get(key) ?? null; },
  };
}

function setup(opts = {}) {
  const panel = element({
    currentLanguage: "ru",
    languageLinks: JSON.stringify(links),
    messageLanguage: "Другой язык: {language}?",
    messageRegion: "По сети: {country}. Другой язык: {language}?",
    messageNetwork: "Страна по сети: {country}",
    keepLanguage: "Оставить: {language}",
    countryUrl: "/country/",
    ...opts.data,
  });
  const message = element();
  const accept = element();
  const dismiss = element();
  const anchor = element({ chooseLanguage: opts.manualCode ?? "es" });
  anchor.href = opts.manualHref ?? `${ORIGIN}/es/projects/priceflow-ai/`;
  panel.querySelector = (selector) => ({
    "[data-language-message]": message,
    "a[data-language-accept]": accept,
    "button[data-language-dismiss]": dismiss,
  })[selector];
  const calls = [];
  const ls = new Map(opts.localEntries);
  const ss = new Map(opts.sessionEntries);
  const doc = {
    querySelector: () => opts.noPanel ? null : panel,
    querySelectorAll: () => [anchor],
    cookie: opts.cookie ?? "",
  };
  const win = {
    location: new URL(opts.path ?? BASE),
    navigator: { languages: opts.languages ?? ["ru-RU"] },
    Intl,
    localStorage: makeStorage(ls),
    sessionStorage: makeStorage(ss),
    async fetch(url, params) {
      calls.push({ url, params });
      if (opts.fetcher) return opts.fetcher();
      return { ok: true, json: async () => ({ country: opts.country ?? "DE" }) };
    },
  };
  return {
    panel, message, accept, dismiss, anchor, calls, ls, ss, doc, win,
    start: () => initLanguageSuggestion(doc, win),
  };
}

test("Russian browser on Russian page + DE: notice only, keep Russian explicitly", async () => {
  const ctx = setup();
  await ctx.start();
  assert.equal(ctx.panel.hidden, false);
  assert.equal(ctx.message.textContent, "Страна по сети: Германия");
  assert.equal(ctx.accept.textContent, "Оставить: Русский");
  assert.equal(ctx.accept.href, `${ORIGIN}/?lang=ru`);
  assert.equal(ctx.ls.size, 0);
  assert.equal(ctx.doc.cookie, "");
  assert.equal(ctx.accept.click().defaultPrevented, true);
  assert.equal(ctx.ls.get(STORE), "ru");
  assert.equal(ctx.doc.cookie, "portfolio_language=ru; Path=/; Max-Age=31536000; SameSite=Lax; Secure");
  assert.equal(ctx.win.location.href, BASE);
  assert.equal(ctx.panel.hidden, true);
});

test("navigator preference wins over region; preserve a localized deep link until click", async () => {
  const path = `${ORIGIN}/en/projects/priceflow-ai/`;
  const ctx = setup({
    path, languages: ["es-MX", "en"], country: "DE", data: { currentLanguage: "en" },
  });
  await ctx.start();
  assert.equal(ctx.panel.hidden, false);
  assert.equal(ctx.message.textContent, "По сети: Germany. Другой язык: Español?");
  assert.equal(ctx.win.location.href, path);
  assert.equal(ctx.accept.href, `${ORIGIN}/es/projects/priceflow-ai/`);
  assert.equal(ctx.ls.size, 0);
  assert.equal(ctx.accept.click().defaultPrevented, false);
  assert.equal(ctx.ls.get(STORE), "es");
  assert.equal(ctx.win.location.href, path);
});

test("a confirmed choice suppresses all advice, even on a different explicit locale", async () => {
  for (const opts of [{ localEntries: [[STORE, "zh-hans"]] }, { cookie: "theme=dark; portfolio_language=es" }]) {
    const ctx = setup({ ...opts, languages: ["de-DE"] });
    await ctx.start();
    assert.equal(ctx.calls.length, 0);
    assert.equal(ctx.panel.hidden, true);
    assert.equal(ctx.win.location.href, BASE);
  }
});

test("country lookup works only as a fallback and sends no credentials or referrer", async () => {
  const ctx = setup({ languages: ["it-IT"], country: "DE" });
  await ctx.start();
  assert.equal(ctx.accept.href, `${ORIGIN}/de/projects/priceflow-ai/`);
  assert.deepEqual(ctx.calls, [{
    url: `${ORIGIN}/country/`,
    params: {
      credentials: "omit", mode: "same-origin", redirect: "error", referrerPolicy: "no-referrer",
      cache: "no-store", headers: { Accept: "application/json" },
    },
  }]);
  assert.equal(ctx.ls.size, 0);
  assert.equal(ctx.doc.cookie, "");
});

test("decline survives a new page in the same session and is not a language choice", async () => {
  const ctx = setup({ languages: ["en-US"] });
  await ctx.start();
  ctx.dismiss.click();
  assert.equal(ctx.panel.hidden, true);
  assert.equal(ctx.ls.size, 0);
  assert.equal(ctx.doc.cookie, "");
  const next = setup({ sessionEntries: ctx.ss });
  assert.equal(ctx.ss.get(DISMISSED), "1");
  await next.start();
  assert.equal(next.panel.hidden, true);
  assert.equal(next.calls.length, 0);
});

test("click while optional country request is pending does not reopen a dismissed panel", async () => {
  let release;
  const ctx = setup({
    languages: ["en-US"],
    fetcher: () => new Promise((resolve) => { release = resolve; }),
  });
  const done = ctx.start();
  assert.equal(ctx.panel.hidden, false);
  ctx.dismiss.click();
  release({ ok: true, json: async () => ({ country: "DE" }) });
  await done;
  assert.equal(ctx.panel.hidden, true);
  assert.equal(ctx.message.textContent, "Другой язык: English?");
});

test("invalid country, unreadable response, same-country or absent data keep same-language page quiet", async () => {
  for (const country of ["de", "DE ", "DÉ", "D", "DE\n", "RUS", "RU", "ZZ"]) {
    const ctx = setup({ country });
    await ctx.start();
    assert.equal(ctx.panel.hidden, true, JSON.stringify(country));
  }
  for (const fetcher of [
    () => { throw new Error("offline"); },
    () => ({ ok: false }),
    () => ({ ok: true, json: async () => { throw new Error("bad JSON"); } }),
  ]) {
    const ctx = setup({ fetcher });
    await ctx.start();
    assert.equal(ctx.panel.hidden, true);
  }
  const noEndpoint = setup({ data: { countryUrl: undefined } });
  await noEndpoint.start();
  assert.equal(noEndpoint.panel.hidden, true);
  assert.equal(noEndpoint.calls.length, 0);
});

test("disallowed URL schemes, credentials, other origins and browser-path tricks never become targets", async () => {
  for (const url of [
    "https://evil.test/",
    "//evil.test/",
    "http://rexileer.test/",
    "https://rexileer.test:444/",
    "https://user:pass@rexileer.test/",
    "https://rexileer.test@evil.test/",
    "javascript:alert(1)",
    "data:text/html,test",
    "blob:https://rexileer.test/example",
    "/\\evil.test/",
    "/e\nvil/",
  ]) assert.equal(sameOriginUrl(url, BASE), null, JSON.stringify(url));
  assert.equal(sameOriginUrl("/en/", BASE), `${ORIGIN}/en/`);
  const ctx = setup({
    languages: ["es"],
    data: {
      countryUrl: "https://evil.test/country",
      languageLinks: JSON.stringify({ ...links, es: { url: "//evil.test/", label: "Español" } }),
    },
  });
  await ctx.start();
  assert.equal(ctx.calls.length, 0);
  assert.equal(ctx.panel.hidden, true);
});

test("manual same-origin menu works with no panel; unsafe links are not remembered", async () => {
  const ctx = setup({ noPanel: true });
  await ctx.start();
  assert.equal(ctx.anchor.click().defaultPrevented, false);
  assert.equal(ctx.ls.get(STORE), "es");
  assert.match(ctx.doc.cookie, /^portfolio_language=es;/);
  const unsafe = setup({ noPanel: true, manualHref: "https://evil.test/" });
  await unsafe.start();
  unsafe.anchor.click();
  assert.equal(unsafe.ls.size, 0);
});

test("no Storage access does not prevent navigation or cookie persistence on HTTP development", async () => {
  const ctx = setup({ path: "http://localhost:8000/", noPanel: true, manualHref: "http://localhost:8000/en/" });
  for (const name of ["localStorage", "sessionStorage"]) {
    Object.defineProperty(ctx.win, name, { get() { throw new Error("blocked"); } });
  }
  await ctx.start();
  assert.equal(ctx.anchor.click().defaultPrevented, false);
  assert.equal(ctx.doc.cookie, "portfolio_language=es; Path=/; Max-Age=31536000; SameSite=Lax");
});

test("accept label and templates are rendered as text; legacy data-template works without Intl", async () => {
  const ctx = setup({
    languages: ["pt-BR"], data: {
      messageLanguage: undefined, template: "Idioma: {language}",
      messageRegion: undefined, countryUrl: undefined,
      languageLinks: JSON.stringify({ "pt-br": { url: "/pt-br/", label: "<b>Português</b>" } }),
    },
  });
  ctx.win.Intl = undefined;
  await ctx.start();
  assert.equal(ctx.message.textContent, "Idioma: <b>Português</b>");
  assert.equal(ctx.accept.textContent, "<b>Português</b>");
  const quiet = setup();
  quiet.win.Intl = {};
  await quiet.start();
  assert.equal(quiet.message.textContent, "Страна по сети: DE");
});

test("only equivalent available routes are suggested; a traditional-Chinese preference is not forced into Simplified Chinese", async () => {
  const unavailable = setup({
    languages: ["es-MX", "de-DE"],
    data: { languageLinks: JSON.stringify({ ru: links.ru, de: links.de }) },
  });
  await unavailable.start();
  assert.equal(unavailable.accept.href, `${ORIGIN}/de/projects/priceflow-ai/`);
  const ctx = setup({ languages: ["zh-Hant-TW", "de-DE"] });
  await ctx.start();
  assert.equal(ctx.accept.href, `${ORIGIN}/de/projects/priceflow-ai/`);
  const simplified = setup({ languages: ["zh-Hans-CN", "de-DE"] });
  await simplified.start();
  assert.equal(simplified.accept.href, `${ORIGIN}/zh-hans/projects/priceflow-ai/`);
});

test("foreign network is confirmed even if the current language matches that country", async () => {
  const ctx = setup({ languages: ["de-DE"], country: "DE", data: { currentLanguage: "de" } });
  await ctx.start();
  assert.equal(ctx.panel.hidden, false);
  assert.match(ctx.message.textContent, /Deutschland/);
  assert.equal(ctx.accept.click().defaultPrevented, true);
  assert.equal(ctx.ls.get(STORE), "de");
});
