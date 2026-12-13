/**
 * Load as an ES module. The initially hidden [data-language-suggestion] holds:
 *   data-current-language="ru"
 *   data-language-links='{"ru":{"url":"/","label":"Русский"},"en":{...}}'
 *   data-message-language="Choose {language}?" (data-template also works)
 *   data-message-region="Network country: {country}. Choose {language}?" (optional)
 *   data-message-network="Network country: {country}" (quiet notice; optional)
 *   data-keep-language="Keep {language}" (required for quiet notice)
 *   data-country-url="/.../" (optional, same origin, returns {"country":"DE"})
 * Children: [data-language-message], a[data-language-accept], button[data-language-dismiss].
 * Ordinary language menu anchors declare data-choose-language="es", etc.
 * The server supplies only equivalent links; this module never rewrites the current URL.
 * Only an explicit language choice persists. Dismissal is remembered for this tab's session.
 */
const SUPPORTED = new Set(["ru", "en", "zh-hans", "es", "pt-br", "fr", "de"]);
const PREFERENCE_KEY = "rexileer.language";
const DISMISSED_KEY = "rexileer.language.dismissed";
const COOKIE_KEY = "portfolio_language";
const UNKNOWN_COUNTRIES = new Set(["AA", "AP", "EU", "XX", "ZZ"]);
const COUNTRY_GROUPS = {
  ru: "RU BY",
  en: "AU GB IE NZ US",
  "zh-hans": "CN",
  es: "AR BO CL CO CR CU DO EC ES GQ GT HN MX NI PA PE PR PY SV UY VE",
  "pt-br": "BR",
  fr: "FR MC",
  de: "AT DE LI",
};

function browserLanguage(value) {
  if (typeof value !== "string") return null;
  const tag = value.toLowerCase();
  if (!/^[a-z]{2,3}(?:-[a-z0-9]{2,8})*$/.test(tag)) return null;
  const [language, ...parts] = tag.split("-");
  if (language === "zh") {
    if (parts.some((part) => ["hant", "hk", "mo", "tw"].includes(part))) return null;
    return "zh-hans";
  }
  if (language === "pt") return "pt-br";
  return SUPPORTED.has(language) ? language : null;
}

function networkLanguage(country) {
  if (!country) return null;
  return Object.keys(COUNTRY_GROUPS).find(
    (language) => COUNTRY_GROUPS[language].split(" ").includes(country),
  ) ?? null;
}

export function sameOriginUrl(value, page) {
  if (typeof value !== "string" || !value.trim() || /[\u0000-\u0020\u007f\\]/.test(value)) {
    return null;
  }
  try {
    const base = new URL(page);
    const url = new URL(value, base);
    if (
      url.origin === base.origin &&
      /^(https?):$/.test(url.protocol) &&
      !url.username &&
      !url.password
    ) return url.href;
  } catch {
    // Missing or invalid URLs are not destinations.
  }
  return null;
}

function parseLinks(raw, page) {
  const links = new Map();
  try {
    const records = JSON.parse(raw);
    if (!records || typeof records !== "object" || Array.isArray(records)) return links;
    for (const language of SUPPORTED) {
      if (!Object.hasOwn(records, language)) continue;
      const { url, label } = records[language] ?? {};
      const href = sameOriginUrl(url, page);
      if (href && typeof label === "string" && label.trim()) {
        links.set(language, { href, label: label.trim() });
      }
    }
  } catch {
    // Malformed server markup must not create broken suggestions.
  }
  return links;
}

function readStorage(win, storage, key) {
  try {
    return win[storage].getItem(key);
  } catch {
    return null;
  }
}

function writeStorage(win, storage, key, value) {
  try {
    win[storage].setItem(key, value);
  } catch {
    // Storage can be disabled. Never block a manual link.
  }
}

function hasConfirmedChoice(doc, win) {
  const saved = readStorage(win, "localStorage", PREFERENCE_KEY);
  if (SUPPORTED.has(saved)) return true;
  try {
    return doc.cookie.split(";").some((part) => {
      const [key, value] = part.trim().split("=", 2);
      return key === COOKIE_KEY && SUPPORTED.has(value);
    });
  } catch {
    return false;
  }
}

function confirmChoice(doc, win, language) {
  writeStorage(win, "localStorage", PREFERENCE_KEY, language);
  try {
    const secure = win.location.protocol === "https:" ? "; Secure" : "";
    doc.cookie =
      `${COOKIE_KEY}=${language}; Path=/; Max-Age=31536000; SameSite=Lax${secure}`;
  } catch {
    // A cookie is a convenience for server-selected neutral routes.
  }
}

async function lookupCountry(win, url) {
  if (!url || typeof win.fetch !== "function") return null;
  try {
    const response = await win.fetch(url, {
      credentials: "omit",
      mode: "same-origin",
      redirect: "error",
      referrerPolicy: "no-referrer",
      cache: "no-store",
      headers: { Accept: "application/json" },
    });
    if (!response.ok) return null;
    const body = await response.json();
    const country = body?.country;
    return typeof country === "string" && /^[A-Z]{2}$/.test(country) && !UNKNOWN_COUNTRIES.has(country)
      ? country
      : null;
  } catch {
    return null;
  }
}

function displayCountry(win, language, country) {
  try {
    const names = new win.Intl.DisplayNames([language], { type: "region", fallback: "none" });
    return names.of(country) || country;
  } catch {
    return country;
  }
}

function substitute(template, replacements) {
  return template.replace(/\{(language|country)\}/g, (_, key) => replacements[key] ?? "");
}

export async function initLanguageSuggestion(doc, win) {
  const panel = doc.querySelector("[data-language-suggestion]");
  const page = win.location.href;
  let closed = false;
  const close = () => {
    closed = true;
    if (panel) panel.hidden = true;
  };
  for (const anchor of doc.querySelectorAll("a[data-choose-language]")) {
    anchor.addEventListener("click", (event) => {
      const language = anchor.dataset.chooseLanguage;
      if (
        event.defaultPrevented ||
        !SUPPORTED.has(language) ||
        !sameOriginUrl(anchor.href, page)
      ) return;
      confirmChoice(doc, win, language);
      close();
    });
  }

  if (!panel) return;
  panel.hidden = true;
  if (hasConfirmedChoice(doc, win) || readStorage(win, "sessionStorage", DISMISSED_KEY) === "1") {
    return;
  }
  const { currentLanguage, messageLanguage, messageRegion, messageNetwork, keepLanguage } =
    panel.dataset;
  const basic = messageLanguage || panel.dataset.template;
  const message = panel.querySelector("[data-language-message]");
  const accept = panel.querySelector("a[data-language-accept]");
  const dismiss = panel.querySelector("button[data-language-dismiss]");
  const links = parseLinks(panel.dataset.languageLinks, page);
  if (!SUPPORTED.has(currentLanguage) || !basic || !message || !accept || !dismiss || !links.size) {
    return;
  }

  let visibleLanguage = null;
  dismiss.addEventListener("click", () => {
    writeStorage(win, "sessionStorage", DISMISSED_KEY, "1");
    close();
  });
  accept.addEventListener("click", (event) => {
    if (!visibleLanguage || closed || event.defaultPrevented) return;
    if (visibleLanguage === currentLanguage) event.preventDefault();
    confirmChoice(doc, win, visibleLanguage);
    close();
  });

  function render(language, country = null) {
    if (closed) return;
    const link = links.get(language);
    if (!link) return;
    const keep = language === currentLanguage;
    if (keep && (!country || !messageNetwork || !keepLanguage)) return;
    const replacements = {
      language: link.label,
      country: country ? displayCountry(win, currentLanguage, country) : "",
    };
    const template = keep ? messageNetwork : (country && messageRegion) || basic;
    message.textContent = substitute(template, replacements);
    accept.textContent = keep ? substitute(keepLanguage, replacements) : link.label;
    accept.href = link.href;
    visibleLanguage = language;
    panel.hidden = false;
  }

  const browser = win.navigator ?? {};
  const preferred = [...(browser.languages ?? []), browser.language]
    .map(browserLanguage).find((code) => links.has(code)) ?? null;
  const endpoint = sameOriginUrl(panel.dataset.countryUrl, page);
  if (preferred && preferred !== currentLanguage) {
    if (!links.has(preferred)) return;
    render(preferred);
    if (messageRegion) {
      const country = await lookupCountry(win, endpoint);
      if (country && country !== "RU") render(preferred, country);
    }
    return;
  }
  if (preferred && (!messageNetwork || !keepLanguage || !links.has(currentLanguage))) return;
  const country = await lookupCountry(win, endpoint);
  if (!country || country === "RU") return;
  const regionalLanguage = networkLanguage(country);
  if (!preferred && regionalLanguage && regionalLanguage !== currentLanguage && links.has(regionalLanguage)) {
    render(regionalLanguage, country);
  } else {
    render(currentLanguage, country);
  }
}

if (typeof window !== "undefined" && typeof document !== "undefined") {
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => initLanguageSuggestion(document, window), { once: true });
  } else {
    initLanguageSuggestion(document, window);
  }
}
