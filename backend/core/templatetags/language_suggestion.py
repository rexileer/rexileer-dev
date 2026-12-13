"""Small, localized preference prompt using the actual links in the picker."""

import json

from django import template
from django.conf import settings
from django.urls import reverse

register = template.Library()
MESSAGES = {
    "ru": (
        "Сменить язык на {language}?",
        "Страна по сети: {country}. Сменить язык на {language}?",
        "Страна по сети: {country}.",
        "Оставить: {language}",
        "Не сейчас",
    ),
    "en": (
        "Switch to {language}?",
        "Network location: {country}. Switch to {language}?",
        "Network location: {country}.",
        "Keep {language}",
        "Not now",
    ),
    "zh-hans": (
        "切换为{language}？",
        "网络位置：{country}。切换为{language}？",
        "网络位置：{country}。",
        "继续使用{language}",
        "暂不",
    ),
    "es": (
        "¿Cambiar a {language}?",
        "Ubicación de red: {country}. ¿Cambiar a {language}?",
        "Ubicación de red: {country}.",
        "Mantener: {language}",
        "Ahora no",
    ),
    "pt-br": (
        "Mudar para {language}?",
        "Localização da rede: {country}. Mudar para {language}?",
        "Localização da rede: {country}.",
        "Manter: {language}",
        "Agora não",
    ),
    "fr": (
        "Passer à cette langue : {language} ?",
        "Localisation du réseau : {country}. Passer à cette langue : {language} ?",
        "Localisation du réseau : {country}.",
        "Garder : {language}",
        "Plus tard",
    ),
    "de": (
        "Sprache wechseln: {language}?",
        "Netzwerkstandort: {country}. Sprache wechseln: {language}?",
        "Netzwerkstandort: {country}.",
        "Beibehalten: {language}",
        "Nicht jetzt",
    ),
}


@register.simple_tag
def language_prompt_data(picker, lang):
    code = lang.lower()
    # Do not suggest jumping from a case or service to an unrelated homepage.
    if (
        not picker
        or picker.get("cross_scope")
        or not {"full", "editions"}.issubset(picker)
    ):
        return None
    language, region, network, keep, dismiss = MESSAGES.get(code, MESSAGES["en"])
    links = {
        tag.lower(): {"label": label, "url": url}
        for tag, label, url in [*picker["full"], *picker["editions"]]
    }
    return {
        "code": code,
        "links": json.dumps(links, ensure_ascii=False),
        "country_url": reverse("language-region")
        if getattr(settings, "PORTFOLIO_TRUST_NETWORK_COUNTRY", False)
        else "",
        "language": language,
        "region": region,
        "network": network,
        "keep": keep,
        "dismiss": dismiss,
    }
