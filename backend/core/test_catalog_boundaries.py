"""Ordinary catalog queries using only synthetic objects and CSS/JS markers."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import TestCase

from core.analytics import COOKIE
from core.models import Project, SiteEvent, VisitLog


class CatalogRequestBoundaries(TestCase):
    @classmethod
    def setUpTestData(cls):
        Project.objects.create(
            slug="fixture-catalog-switch",
            title_ru="Каталожный стенд",
            title_en="Catalog Demo",
            status=Project.Status.PUBLISHED,
        )

    def setUp(self):
        work = self.enterContext(TemporaryDirectory())
        root = Path(work)
        for path in (
            "styles.css",
            "script.js",
            "assets/fonts/fonts.css",
            "assets/js/lab-model.mjs",
            "assets/js/process-lab.mjs",
        ):
            file = root / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("/* synthetic test asset */")
        self.enterContext(patch("core.views.SITE_DIR", root))
        self.key = self.enterContext(
            patch("core.analytics.analytics_key", return_value="test-analytics-key")
        )
        self.headers = {"HTTP_USER_AGENT": "Mozilla/5.0 (X11; Linux x86_64)"}

    def test_public_search_does_not_create_analytics_attribution(self):
        incoming = "http://localhost/projects/?q=Catalog+Demo"
        for path in ("/projects/", "/work/", "/en/projects/", "/en/work/"):
            with self.subTest(path=path):
                result = self.client.get(
                    path, {"q": "Catalog Demo"}, HTTP_REFERER=incoming, **self.headers
                )
                self.assertEqual(result.status_code, 200)
                self.assertEqual(
                    [item["id"] for item in result.context["selected"]],
                    ["fixture-catalog-switch"],
                )
                self.assertEqual(VisitLog.objects.count(), 0)
                self.assertEqual(SiteEvent.objects.count(), 0)
                self.assertNotIn(COOKIE, result.cookies)
                self.assertEqual(result.headers["Referrer-Policy"], "no-referrer")
                # This header controls subsequent browser requests, not this request.
                self.assertEqual(result.wsgi_request.headers["Referer"], incoming)
                self.assertIn("q=Catalog+Demo", result.context["language_url"])
                self.assertNotIn("?", result.context["canonical"])
        self.key.assert_not_called()

    def test_query_variants_are_not_stored_but_bare_catalog_is_unchanged(self):
        for query in (
            {"q": "Catalog Demo"},
            {"q": ""},
            {"category": "ai"},
            {"category": "unknown"},
            {"view": "cards"},
        ):
            for method in (self.client.get, self.client.head):
                response = method("/projects/", query)
                self.assertEqual(response.status_code, 200)
                self.assertIn("no-store", response.headers["Cache-Control"])
        plain = self.client.get("/projects/", **self.headers)
        self.assertEqual(plain.headers["Cache-Control"], "no-cache")
        category = self.client.get("/projects/", {"category": "ai"}, **self.headers)
        self.assertIn("no-store", category.headers["Cache-Control"])
        unrelated = self.client.get("/services/", {"q": "Menu"}, **self.headers)
        self.assertEqual(unrelated.headers["Cache-Control"], "no-cache")
        self.assertCountEqual(
            VisitLog.objects.values_list("path", flat=True),
            ["/projects/", "/projects/", "/services/"],
        )
