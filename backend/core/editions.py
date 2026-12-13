"""Small opt-in editions. They do not use or fall back to RU/EN database fields."""

import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_safe

from .models import Project
from .presentation import BASE_URL, image_srcset, registry, structured_data

EDITION_DIR = Path(__file__).parent / "data" / "editions"
LANGUAGES = {
    "zh-hans": "zh-Hans",
    "es": "es",
    "pt-br": "pt-BR",
    "fr": "fr",
    "de": "de",
}
CASES = ("meatbot-production-crm", "priceflow-ai", "ai-consultant-bitrix-rag")
LANGUAGE_LABEL = {
    "ru": "Выбрать язык",
    "en": "Choose language",
    "zh-Hans": "选择语言",
    "es": "Elegir idioma",
    "pt-BR": "Escolher idioma",
    "fr": "Choisir la langue",
    "de": "Sprache wählen",
}


UI = {
    "zh-hans": {
        "skip": "跳到主要内容",
        "image": "项目实际界面，数据已匿名化。",
        "privacy": "隐私与数据分析",
    },
    "es": {
        "skip": "Saltar al contenido",
        "image": "Interfaz real del proyecto con datos anonimizados.",
        "privacy": "Privacidad y analítica",
    },
    "pt-br": {
        "skip": "Pular para o conteúdo",
        "image": "Interface real do projeto com dados anonimizados.",
        "privacy": "Privacidade e análise de dados",
    },
    "fr": {
        "skip": "Aller au contenu",
        "image": "Interface réelle du projet avec des données anonymisées.",
        "privacy": "Confidentialité et statistiques",
    },
    "de": {
        "skip": "Zum Inhalt",
        "image": "Originalansicht des Projekts mit anonymisierten Daten.",
        "privacy": "Datenschutz und Analyse",
    },
}


def _has_text(data, names):
    return isinstance(data, dict) and all(
        isinstance(data.get(key), str) and data[key].strip() for key in names.split()
    )


def complete(data, code):
    """Fail closed: only a complete, explicitly named package may be advertised."""
    return (
        isinstance(data, dict)
        and data.get("locale") == code
        and data.get("lang") == LANGUAGES[code]
        and _has_text(data, "lang_name")
        and _has_text(data.get("nav"), "cases services contact")
        and _has_text(data.get("hero"), "title body cta")
        and _has_text(
            data.get("sections"),
            "services_title cases_title contact_title contact_body "
            "email_cta telegram_cta back problem solution",
        )
        and isinstance(data.get("services"), list)
        and len(data["services"]) == 4
        and all(_has_text(item, "title body") for item in data["services"])
        and isinstance(data.get("cases"), dict)
        and set(data["cases"]) == set(CASES)
        and all(
            _has_text(item, "title summary problem solution")
            for item in data["cases"].values()
        )
    )


@lru_cache(maxsize=len(LANGUAGES))
def _load(code):
    # Only called with the fixed keys from LANGUAGES, never URL/config values.
    try:
        data = json.loads((EDITION_DIR / f"{code}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if complete(data, code) else None


def ready():
    selected = settings.PORTFOLIO_READY_LOCALES
    return {
        code: data
        for code in LANGUAGES
        if code in selected and (data := _load(code)) is not None
    }


def language_picker(lang, editions, slug=None, *, source=None):
    if not editions:
        return None
    path = f"/projects/{slug}/" if slug else "/"
    ru, en = path, "/en" + path
    home_label = ""
    if source:
        # A full-only page has no short translation. Preserve the existing
        # RU/EN route and its sanitized filter, and label all other links.
        _, query, value = source["language_url"].partition("?")
        ru = source["ru_url"].removeprefix(BASE_URL) + query + value
        en = source["en_url"].removeprefix(BASE_URL) + query + value
        home_label = "Главные страницы" if lang == "ru" else "Homepages"
    return {
        "label": LANGUAGE_LABEL[lang],
        "short": {"pt-BR": "PT-BR", "zh-Hans": "中文"}.get(lang, lang.upper()),
        "full": (("ru", "Русский", ru), ("en", "English", en)),
        "editions": [
            (data["lang"], data["lang_name"], f"/{code}{path}")
            for code, data in editions.items()
        ],
        "home_label": home_label,
        "cross_scope": bool(source),
    }


def _cover(slug, current_url, title):
    # Only use the reviewed local image if still active. Do not copy admin URLs
    # or label a replacement image as the original anonymized interface.
    asset = registry().get(slug, {}).get("cover_asset", {})
    if current_url == asset.get("url") and current_url.startswith(
        f"/assets/projects/{slug}/"
    ):
        return {**asset, "alt": title, "srcset": image_srcset(asset)}


@require_safe
def serve_edition(request, locale, slug=None):
    editions = ready()
    if locale not in editions or (slug is not None and slug not in CASES):
        raise Http404
    published = dict(
        Project.objects.filter(
            status=Project.Status.PUBLISHED, slug__in=CASES
        ).values_list("slug", "cover_image_url")
    )
    if slug is not None and slug not in published:
        raise Http404

    data = editions[locale]
    project = data["cases"].get(slug)
    home = f"/{locale}/"
    cases = {
        key: {
            **data["cases"][key],
            "url": f"{home}projects/{key}/",
            "cover": _cover(key, published[key], data["cases"][key]["title"]),
        }
        for key in CASES
        if key in published
    }
    context = {
        "copy": data,
        "ui": UI[locale],
        "lang": data["lang"],
        "home_url": home,
        "picker": language_picker(data["lang"], editions, slug),
        "selected": cases.values(),
        "project": cases.get(slug),
        "canonical": BASE_URL + (cases[slug]["url"] if project else home),
        "origin": BASE_URL,
        "title": (project or data["hero"])["title"] + " — Rexileer",
        "description": project["summary"] if project else data["hero"]["body"],
    }
    context["schema"] = structured_data(
        context, "CreativeWork" if project else "WebPage"
    )
    response = render(request, "core/site/edition.html", context)
    response["Content-Language"] = data["lang"]
    response["Cache-Control"] = "no-cache"
    return response
