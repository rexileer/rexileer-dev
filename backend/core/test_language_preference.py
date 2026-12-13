from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, override_settings

from .language_preference import (
    COOKIE,
    browser_language,
    language_region,
    localized_home,
)


class LanguagePreferenceTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.home = localized_home(lambda request: HttpResponse("Russian homepage"))

    def test_quality_and_script(self):
        supported = {"ru", "en", "es", "zh-hans", "pt-br"}
        self.assertEqual(browser_language("es-MX;q=0.9,ru-RU;q=1.0", supported), "ru")
        self.assertEqual(browser_language("zh-CN,en;q=0.4", supported), "zh-hans")
        self.assertEqual(browser_language("zh-Hant-HK,en;q=0.4", supported), "en")
        self.assertEqual(browser_language("pt-PT,es;q=0.4", supported), "pt-br")
        self.assertIsNone(browser_language("*;q=1,es;q=0,ru;q=999", supported))
        self.assertEqual(browser_language("fr-CA,es;q=0.7,en;q=0.6", supported), "es")

    @patch("core.language_preference.editions.ready", return_value={"es": {}})
    def test_vpn_country_does_not_override_russian(self, _):
        result = self.home(
            self.factory.get(
                "/", HTTP_ACCEPT_LANGUAGE="ru,en;q=0.7", HTTP_X_PORTFOLIO_COUNTRY="DE"
            )
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.content, b"Russian homepage")
        self.assertIn("Accept-Language", result["Vary"])
        self.assertIn("no-store", result["Cache-Control"])

    @patch("core.language_preference.editions.ready", return_value={"es": {}})
    def test_preference_and_campaign_link(self, _):
        request = self.factory.get("/", HTTP_ACCEPT_LANGUAGE="es-MX,en;q=0.7")
        result = self.home(request)
        self.assertEqual(result["Location"], "/es/")
        self.assertNotIn(COOKIE, result.cookies)
        request.COOKIES[COOKIE] = "ru"
        self.assertEqual(self.home(request).status_code, 200)
        explicit = self.home(
            self.factory.get("/?lang=ru", secure=True, HTTP_ACCEPT_LANGUAGE="es")
        )
        self.assertEqual(explicit.status_code, 200)
        self.assertEqual(explicit.content, b"Russian homepage")
        self.assertNotIn("Location", explicit)
        self.assertIn("no-store", explicit["Cache-Control"])
        self.assertEqual(explicit.cookies[COOKIE].value, "ru")
        self.assertTrue(explicit.cookies[COOKIE]["secure"])
        self.assertEqual(
            self.home(
                self.factory.get("/?utm_source=example", HTTP_ACCEPT_LANGUAGE="es")
            ).status_code,
            200,
        )

    @patch("core.language_preference.editions.ready", return_value={})
    def test_no_language_redirect_before_release(self, _):
        self.assertEqual(
            self.home(self.factory.get("/", HTTP_ACCEPT_LANGUAGE="en")).status_code, 200
        )

    @override_settings(PORTFOLIO_TRUST_NETWORK_COUNTRY=False)
    def test_country_untrusted_by_default(self):
        request = self.factory.get(
            "/api/language-region/", HTTP_X_PORTFOLIO_COUNTRY="DE"
        )
        self.assertJSONEqual(language_region(request).content, {"country": None})
        with override_settings(PORTFOLIO_TRUST_NETWORK_COUNTRY=True):
            result = language_region(request)
            self.assertJSONEqual(result.content, {"country": "DE"})
            self.assertIn("no-store", result["Cache-Control"])
            for candidate in ("XX", "de", "GB,FR", "<script>"):
                request.META["HTTP_X_PORTFOLIO_COUNTRY"] = candidate
                self.assertJSONEqual(
                    language_region(request).content, {"country": None}
                )
