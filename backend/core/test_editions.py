"""Public HTTP contract for the small, explicitly enabled editions."""

import json
from copy import deepcopy
from xml.etree import ElementTree

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils.html import escape

from . import editions
from .models import Project
from .presentation import BASE_URL


@override_settings(PORTFOLIO_READY_LOCALES=frozenset(editions.LANGUAGES))
class EditionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio_registry", verbosity=0)

    def test_all_published_pages_and_sitemap(self):
        copies = editions.ready()
        self.assertEqual(list(copies), list(editions.LANGUAGES))
        xml = ElementTree.fromstring(self.client.get("/sitemap.xml").content)
        sitemap = [loc.text for loc in xml.findall(".//{*}loc")]
        for code, data in copies.items():
            for slug in (None, *editions.CASES):
                tail = f"/projects/{slug}/" if slug else "/"
                path = f"/{code}{tail}"
                with self.subTest(path=path):
                    response = self.client.get(path, {"private": "do-not-propagate"})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response["Content-Language"], data["lang"])
                    self.assertContains(response, f'<html lang="{data["lang"]}">')
                    self.assertContains(response, "<h1", count=1)
                    self.assertNotContains(response, "do-not-propagate")
                    self.assertNotContains(response, "data-event=")
                    self.assertContains(
                        response, 'href="mailto:grebenkin.d.s.work@gmail.com"'
                    )
                    self.assertContains(response, 'href="https://t.me/rexileer"')
                    self.assertContains(response, "data-choose-language=", count=7)
                    self.assertContains(response, 'rel="alternate"', count=5)
                    self.assertContains(
                        response, f'rel="canonical" href="{BASE_URL}{path}"'
                    )
                    self.assertEqual(sitemap.count(BASE_URL + path), 1)
                    schema = json.loads(response.context["schema"])
                    self.assertEqual(schema["inLanguage"], data["lang"])
                    self.assertEqual(schema["url"], BASE_URL + path)
                    for other, tag in editions.LANGUAGES.items():
                        self.assertContains(
                            response,
                            f'hreflang="{tag}" href="{BASE_URL}/{other}{tail}"',
                        )
                    if slug:
                        for value in data["cases"][slug].values():
                            self.assertContains(response, escape(value))
                        self.assertContains(response, f"/assets/projects/{slug}/")
                        self.assertContains(response, f'href="{tail}"')
                        self.assertContains(response, f'href="/en{tail}"')
                    else:
                        for item in [data["hero"], *data["services"]]:
                            for value in item.values():
                                self.assertContains(response, escape(value))
                        self.assertContains(response, 'href="/?lang=ru"')
                        self.assertContains(response, 'href="/en/"')
                    self.assertEqual(self.client.head(path).content, b"")

    def test_full_site_switches_only_between_real_equivalents(self):
        for prefix in ("", "/en"):
            for slug in (None, *editions.CASES):
                tail = f"/projects/{slug}/" if slug else "/"
                response = self.client.get(prefix + tail)
                self.assertContains(response, "data-choose-language=", count=7)
                self.assertContains(response, "data-language-suggestion")
                self.assertContains(response, f'href="/zh-hans{tail}"')
                self.assertNotContains(response, 'hreflang="zh-Hans"')
            for tail in ("/projects/", "/services/", "/privacy/", "/work/"):
                response = self.client.get(prefix + tail, {"category": "ai"})
                self.assertContains(response, 'href="/de/"')
                self.assertNotContains(response, f'href="/de{tail}"')
                self.assertNotContains(response, "data-language-suggestion")
                self.assertContains(
                    response, "Homepages" if prefix else "Главные страницы"
                )
                if tail in ("/projects/", "/work/"):
                    self.assertContains(response, f'href="{tail}?category=ai"')
                    self.assertContains(response, f'href="/en{tail}?category=ai"')

    def test_explicit_russian_without_cookie_round_trip(self):
        for method in ("get", "head"):
            self.client.cookies.clear()
            response = getattr(self.client, method)(
                "/?lang=ru", HTTP_ACCEPT_LANGUAGE="en-US", HTTP_X_PORTFOLIO_COUNTRY="DE"
            )
            self.assertEqual(response.status_code, 200)
            self.assertNotIn("Location", response)
            self.assertEqual(response["Content-Language"], "ru")
            self.assertIn("no-store", response["Cache-Control"])
            if method == "get":
                self.assertContains(response, f'rel="canonical" href="{BASE_URL}/"')
                self.assertContains(response, '<html lang="ru">')
            else:
                self.assertEqual(response.content, b"")
        self.client.cookies.clear()
        auto = self.client.get("/", HTTP_ACCEPT_LANGUAGE="en-US")
        self.assertEqual(auto["Location"], "/en/")
        with override_settings(PORTFOLIO_READY_LOCALES=frozenset()):
            response = self.client.get("/?lang=ru", HTTP_ACCEPT_LANGUAGE="en-US")
            self.assertEqual(response.status_code, 200)
            self.assertNotIn("portfolio_language", response.cookies)
            self.assertNotContains(response, "data-edition-picker")

    def test_partial_and_disabled_rollout(self):
        with override_settings(PORTFOLIO_READY_LOCALES={"es", "unexpected"}):
            self.assertContains(self.client.get("/es/"), 'rel="alternate"', count=1)
            self.assertContains(self.client.get("/"), "data-choose-language=", count=3)
            for path in ("/es/work/", "/fr/", "/es/projects/hidden/", "/unexpected/"):
                self.assertEqual(self.client.get(path).status_code, 404)
        with override_settings(PORTFOLIO_READY_LOCALES=frozenset()):
            self.assertNotContains(self.client.get("/"), "data-edition-picker")
            self.assertNotContains(self.client.get("/"), "/assets/css/editions.css")
            self.assertNotContains(self.client.get("/sitemap.xml"), BASE_URL + "/es/")
            self.assertEqual(self.client.get("/es/").status_code, 404)

    def test_unpublishing_hides_cases_without_removing_home(self):
        item = Project.objects.filter(slug="priceflow-ai")
        item.update(cover_image_url="https://example.com/replacement.webp")
        response = self.client.get("/de/projects/priceflow-ai/")
        self.assertNotContains(response, "example.com")
        self.assertNotContains(response, "/assets/projects/priceflow-ai/")
        item.update(status=Project.Status.ARCHIVED)
        path = "/de/projects/priceflow-ai/"
        self.assertNotContains(self.client.get("/de/"), path)
        self.assertNotContains(self.client.get("/sitemap.xml"), path)
        self.assertEqual(self.client.get(path).status_code, 404)
        Project.objects.all().update(status=Project.Status.DRAFT)
        home = self.client.get("/pt-br/")
        self.assertNotContains(home, "#cases")
        self.assertNotContains(home, 'id="cases"')
        self.assertContains(home, 'id="services"')

    def test_invalid_packages_cannot_be_advertised(self):
        data = deepcopy(editions.ready()["es"])
        self.assertFalse(editions.complete(data, "fr"))
        data["cases"]["priceflow-ai"]["solution"] = "  "
        self.assertFalse(editions.complete(data, "es"))
        for key in ("services", "hero", "nav", "sections"):
            broken = {**editions.ready()["es"], key: None}
            self.assertFalse(editions.complete(broken, "es"))

    def test_local_asset_mime_types(self):
        for path, mime in (
            ("css/editions.css", "text/css"),
            ("js/edition-picker.js", "text/javascript"),
            ("js/language-suggestion-v1.mjs", "text/javascript"),
        ):
            response = self.client.get(f"/assets/{path}")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response["Content-Type"].split(";")[0], mime)
