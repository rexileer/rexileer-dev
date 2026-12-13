"""Two versioned, fixed assets; never a general purpose file route."""

from pathlib import Path

from django.http import HttpResponse, HttpResponseNotAllowed, HttpResponseNotFound
from django.utils.cache import add_never_cache_headers

from .gate import enabled

_ASSETS_DIR = Path(__file__).with_name("assets")
_ASSETS = {
    "meatbot-native.css": "text/css; charset=utf-8",
    "meatbot-native.js": "text/javascript; charset=utf-8",
}


def protected(response: HttpResponse) -> HttpResponse:
    add_never_cache_headers(response)
    response["X-Content-Type-Options"] = "nosniff"
    return response


def missing(request, remainder="") -> HttpResponse:
    return protected(HttpResponseNotFound())


def asset(request, filename: str) -> HttpResponse:
    if not enabled() or filename not in _ASSETS:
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
