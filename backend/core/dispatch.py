"""A self-contained schedule prototype. No model, forms, or public tracking."""

from pathlib import Path

from django.conf import settings
from django.http import FileResponse, HttpResponseNotAllowed, HttpResponseNotFound
from django.shortcuts import render
from django.views.decorators.cache import never_cache

_ASSETS = Path(__file__).with_name("dispatch_assets")
_CONTENT_TYPES = {"dispatch.css": "text/css", "dispatch.mjs": "text/javascript"}
_CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; "
    "img-src 'self'; connect-src 'none'; form-action 'none'; base-uri 'none'; "
    "frame-ancestors 'none'"
)


@never_cache
def dispatch(request, asset=None):
    if not settings.PORTFOLIO_DISPATCH_ENABLED:
        return HttpResponseNotFound()
    if request.method not in {"GET", "HEAD"}:
        return HttpResponseNotAllowed(["GET", "HEAD"])
    if asset is None:
        response = render(request, "core/site/dispatch.html")
        response["Content-Security-Policy"] = _CSP
    elif asset in _CONTENT_TYPES:
        response = FileResponse(
            (_ASSETS / asset).open("rb"), content_type=_CONTENT_TYPES[asset]
        )
    else:
        return HttpResponseNotFound()
    response["X-Robots-Tag"] = "noindex, nofollow"
    response["Referrer-Policy"] = "no-referrer"
    return response
