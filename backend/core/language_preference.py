"""Language preference is separate from network location."""

import re
from decimal import Decimal
from functools import wraps

from django.conf import settings
from django.http import HttpResponseRedirect, JsonResponse
from django.utils.cache import add_never_cache_headers, patch_vary_headers
from django.views.decorators.http import require_safe

from . import editions

COOKIE = "portfolio_language"
ACCEPTED = re.compile(
    r"(?P<tag>[a-zA-Z]{1,8}(?:-[a-zA-Z0-9]{1,8})*|\*)"
    r"(?:\s*;\s*q=(?P<weight>0(?:\.[0-9]{0,3})?|1(?:\.0{0,3})?))?",
    re.I,
)


def available_languages():
    return {"ru", "en", *editions.ready()}


def browser_language(value, supported):
    # Bound input; invalid pieces cannot cause an automatic choice.
    ranked = []
    for part in value[:2048].split(",")[:24]:
        match = ACCEPTED.fullmatch(part.strip())
        if not match:
            continue
        tag = match["tag"].lower()
        weight = Decimal(match["weight"] or "1")
        primary = tag.split("-")[0]
        if primary == "zh":
            pieces = set(tag.split("-")[1:])
            if pieces & {"hant", "hk", "mo", "tw"}:
                continue
            primary = "zh-hans"
        elif primary == "pt":
            primary = "pt-br"
        if weight and primary in supported:
            ranked.append((weight, primary))
    return max(ranked, default=(0, None), key=lambda x: x[0])[1]


def _remember(response, request, code):
    response.set_cookie(
        COOKIE, code, max_age=31536000, samesite="Lax", secure=request.is_secure()
    )
    return response


def localized_home(view):
    @wraps(view)
    def home(request, *args, **kwargs):
        supported = available_languages()
        if len(supported) == 2 or request.method not in {"GET", "HEAD"}:
            return view(request, *args, **kwargs)
        explicit = request.GET.get("lang", "").lower() if len(request.GET) == 1 else ""
        if explicit in supported:
            # "/" negotiates again if a browser or ingress drops the cookie.
            # Serve explicit Russian in place; the page stays canonical at "/".
            response = (
                view(request, *args, **kwargs)
                if explicit == "ru"
                else HttpResponseRedirect(f"/{explicit}/")
            )
            response = _remember(response, request, explicit)
        elif request.GET:
            # Campaign/referral links must keep their query and intended page.
            return view(request, *args, **kwargs)
        else:
            saved = request.COOKIES.get(COOKIE, "").lower()
            choice = (
                saved
                if saved in supported
                else browser_language(
                    request.headers.get("Accept-Language", ""), supported
                )
            )
            response = (
                HttpResponseRedirect(f"/{choice}/")
                if choice and choice != "ru"
                else view(request, *args, **kwargs)
            )
        add_never_cache_headers(response)
        patch_vary_headers(response, ["Accept-Language", "Cookie"])
        return response

    return home


@require_safe
def language_region(request):
    """Report a network country only from the operator's trusted ingress."""
    country = None
    if getattr(settings, "PORTFOLIO_TRUST_NETWORK_COUNTRY", False):
        # The origin must be private or its ingress must overwrite this header.
        value = request.META.get("HTTP_X_PORTFOLIO_COUNTRY", "")
        if re.fullmatch(r"[A-Z]{2}", value) and value not in {
            "AA",
            "AP",
            "EU",
            "XX",
            "ZZ",
        }:
            country = value
    response = JsonResponse({"country": country})
    add_never_cache_headers(response)
    return response
