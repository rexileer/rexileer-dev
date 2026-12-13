from core.dispatch import dispatch
from core.editions import LANGUAGES, serve_edition
from core.language_preference import language_region, localized_home
from core.views import (
    robots_txt,
    serve_asset,
    serve_site,
    site_data,
    site_event,
    sitemap,
)
from django.contrib import admin
from django.urls import include, path, re_path

urlpatterns = [
    path("labs/dispatch/", dispatch, name="dispatch-demo"),
    path(
        "labs/dispatch/dispatch.css",
        dispatch,
        {"asset": "dispatch.css"},
        name="dispatch-css",
    ),
    path(
        "labs/dispatch/dispatch.mjs",
        dispatch,
        {"asset": "dispatch.mjs"},
        name="dispatch-js",
    ),
    path("_case-demo/", include("rexileer_case_demos.urls")),
    path("admin/", admin.site.urls),
    path("api/site-data/", site_data),
    path("api/language-region/", language_region, name="language-region"),
    path("api/events/", site_event),
    path("sitemap.xml", sitemap),
    path("robots.txt", robots_txt),
    path("projects/", serve_site, {"path": "index.html"}),
    path("projects/<slug:slug>/", serve_site, {"path": "index.html"}),
    path("work/", serve_site, {"path": "index.html"}),
    path("privacy/", serve_site),
    path("en/privacy/", serve_site, {"lang": "en"}),
    path("services/", serve_site),
    path("services/<slug:slug>/", serve_site),
    path("en/", serve_site, {"lang": "en"}),
    path("en/services/", serve_site, {"lang": "en"}),
    path("en/services/<slug:slug>/", serve_site, {"lang": "en"}),
    path("en/projects/", serve_site, {"lang": "en"}),
    path("en/projects/<slug:slug>/", serve_site, {"lang": "en"}),
    path("en/work/", serve_site, {"lang": "en"}),
    re_path(r"^assets/(?P<path>.+)$", serve_asset),
    path("", localized_home(serve_site), {"path": "index.html"}),
    re_path(r"^(?P<path>styles\.css|script\.js)$", serve_site),
]

for locale in LANGUAGES:
    urlpatterns += [
        path(f"{locale}/", serve_edition, {"locale": locale}),
        path(f"{locale}/projects/<slug:slug>/", serve_edition, {"locale": locale}),
    ]

handler404 = "core.views.not_found"
