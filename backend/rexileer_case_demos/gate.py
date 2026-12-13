"""Case demo allowlist. The host supplies the canonical case slug and active locale."""

from dataclasses import dataclass

from django.conf import settings
from django.http import HttpResponse
from django.urls import NoReverseMatch, reverse
from django.utils.cache import add_never_cache_headers

CASE_KEY = "meatbot-production-crm"
ANCHOR = "#demo-meatbot"
NAMESPACE = "rexileer_case_demos"
ASSET_NAMES = ("meatbot-native.css", "meatbot-native.js")
LABELS = {"ru": "Попробовать", "en": "Try it"}


@dataclass(frozen=True)
class CaseDemo:
    template: str
    caption: str
    anchor: str
    css_url: str
    js_url: str


def enabled() -> bool:
    # A string "0"/"false"/"1" is not a trusted Boolean setting.
    return getattr(settings, "PORTFOLIO_DEMOS_ENABLED", False) is True


def demo_for_case(case_key: str, language: str) -> CaseDemo | None:
    if case_key != CASE_KEY or language not in LABELS or not enabled():
        return None
    try:
        css, js = (
            reverse(f"{NAMESPACE}:asset", kwargs={"filename": name})
            for name in ASSET_NAMES
        )
    except NoReverseMatch:
        # A partial installation must not break the existing case page.
        return None
    return CaseDemo(
        template=f"rexileer_case_demos/meatbot-{language}.html",
        caption=LABELS[language],
        anchor=ANCHOR,
        css_url=css,
        js_url=js,
    )


def guard_case_cache(response: HttpResponse, case_key: str) -> HttpResponse:
    # Apply in BOTH flag states to the pilot case only. The edge must also bypass
    # any cache built before this release; see the closed-copy rollback checks.
    if case_key == CASE_KEY:
        add_never_cache_headers(response)
    return response
