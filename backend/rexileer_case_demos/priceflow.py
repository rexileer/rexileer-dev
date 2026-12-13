"""Independently gated, offline-only PriceFlow case demo."""

from pathlib import Path

from django.conf import settings
from django.http import HttpResponse, HttpResponseNotAllowed
from django.urls import NoReverseMatch, reverse
from django.utils.cache import add_never_cache_headers

from .gate import NAMESPACE, CaseDemo, enabled
from .views import missing, protected

_CAPTIONS = {"ru": "Сверить строку прайса", "en": "Match a price list row"}
CASE_KEY = "priceflow-ai"
_ASSETS_DIR = Path(__file__).with_name("assets")
_ASSETS = {
    "priceflow-native.css": "text/css; charset=utf-8",
    "priceflow-native.js": "text/javascript; charset=utf-8",
}


def priceflow_enabled() -> bool:
    # PriceFlow has its own switch; the existing global switch remains a kill switch.
    return enabled() and getattr(settings, "PORTFOLIO_PRICEFLOW_ENABLED", False) is True


def priceflow_for_case(case_key: str, language: str) -> CaseDemo | None:
    if case_key != CASE_KEY or language not in _CAPTIONS or not priceflow_enabled():
        return None
    try:
        css, js = (
            reverse(f"{NAMESPACE}:priceflow_asset", kwargs={"filename": name})
            for name in _ASSETS
        )
    except NoReverseMatch:
        return None
    return CaseDemo(
        template=f"rexileer_case_demos/priceflow-{language}.html",
        caption=_CAPTIONS[language],
        anchor="#demo-priceflow",
        css_url=css,
        js_url=js,
    )


def guard_priceflow_cache(response: HttpResponse, case_key: str) -> HttpResponse:
    if case_key == CASE_KEY:
        add_never_cache_headers(response)
    return response


def priceflow_asset(request, filename: str) -> HttpResponse:
    if not priceflow_enabled() or filename not in _ASSETS:
        return missing(request)
    if request.method not in {"GET", "HEAD"}:
        return protected(HttpResponseNotAllowed(["GET", "HEAD"]))
    try:
        data = (_ASSETS_DIR / filename).read_bytes()
    except OSError:
        return missing(request)
    response = HttpResponse(
        data if request.method == "GET" else b"", content_type=_ASSETS[filename]
    )
    response["Content-Length"] = str(len(data))
    return protected(response)
