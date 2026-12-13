"""Public catalog navigation; this module does not store or log search strings."""

import re
from unicodedata import normalize
from urllib.parse import urlencode

from .content import CATEGORIES

CATEGORY_IDS = frozenset(category["id"] for category in CATEGORIES)
QUERY_LIMIT = 80
WORDS = re.compile(r"[\w+#]+", re.UNICODE)
BITRIX24_ALIAS = re.compile(r"\b(?:bitrix|битрикс)[ -]*24\b")


def _tokens(text):
    text = normalize("NFKC", text).casefold()
    return WORDS.findall(BITRIX24_ALIAS.sub("bitrix24", text))


def query_state(params):
    raw = params.get("q", "")[:QUERY_LIMIT]
    query = " ".join(WORDS.findall(normalize("NFKC", raw)))[:QUERY_LIMIT].rstrip()
    category = params.get("category", "")
    return query, category if category in CATEGORY_IDS else ""


def with_filters(path, query="", category=""):
    params = {}
    if category:
        params["category"] = category
    if query:
        params["q"] = query
    return path + ("?" + urlencode(params) if params else "")


def _matches(word, index):
    if len(word) <= 2:
        return word in index
    return any(word in entry for entry in index)


def browse(projects, *, query, category, is_work):
    words = _tokens(query)
    result = []
    for project in projects:
        if not words and project["featured"] == is_work:
            continue
        if category and category not in project["categories"]:
            continue
        if words:
            index = _tokens(
                " ".join(
                    (
                        project["id"],
                        *project["search_titles"],
                        *project["tags"],
                        *project.get("search_context", ()),
                    )
                )
            )
            if not all(_matches(word, index) for word in words):
                continue
        result.append(project)
    return result
