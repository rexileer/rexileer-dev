from itertools import product

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .editions import LANGUAGES
from .models import VisitLog


class DispatchDisabledTests(SimpleTestCase):
    @override_settings(PORTFOLIO_DISPATCH_ENABLED=False)
    def test_page_and_own_resources_are_not_available(self):
        for route in ("dispatch-demo", "dispatch-css", "dispatch-js"):
            with self.subTest(route=route):
                result = self.client.get(reverse(route))
                self.assertEqual(result.status_code, 404)
                self.assertNotContains(result, "Выезд без накладок", status_code=404)
        self.assertEqual(self.client.post(reverse("dispatch-demo")).status_code, 404)


@override_settings(PORTFOLIO_DISPATCH_ENABLED=True)
class DispatchEnabledTests(SimpleTestCase):
    def test_page_is_anonymous_server_rendered_and_nonindexable(self):
        result = self.client.get(reverse("dispatch-demo"))
        self.assertContains(result, "Выезд без накладок")
        self.assertContains(result, "На тестовых данных")
        self.assertContains(result, "11:00 не подходит")
        self.assertContains(result, "Включите JavaScript")
        self.assertNotContains(result, "https://")
        self.assertNotContains(result, "/api/events/")
        self.assertNotContains(result, "/script.js")
        self.assertEqual(result["X-Robots-Tag"], "noindex, nofollow")
        self.assertEqual(result["Referrer-Policy"], "no-referrer")
        self.assertIn("connect-src 'none'", result["Content-Security-Policy"])
        self.assertIn("form-action 'none'", result["Content-Security-Policy"])
        self.assertIn("no-store", result["Cache-Control"])
        self.assertFalse(result.cookies)

    def test_head_matches_get_headers(self):
        response = self.client.head(reverse("dispatch-demo"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.content)
        self.assertIn("frame-ancestors 'none'", response["Content-Security-Policy"])

    def test_own_resources_use_the_expected_types(self):
        for route, mime, content in (
            ("dispatch-css", "text/css", ".slots input"),
            ("dispatch-js", "text/javascript", "export function checkSlot"),
        ):
            with self.subTest(route=route):
                result = self.client.get(reverse(route))
                self.assertEqual(result["Content-Type"], mime)
                self.assertIn(content.encode(), b"".join(result.streaming_content))
                self.assertIn("no-store", result["Cache-Control"])

    def test_unsupported_method_cannot_book_a_slot(self):
        result = self.client.post(reverse("dispatch-demo"), {"start": 720})
        self.assertEqual(result.status_code, 405)


@override_settings(PORTFOLIO_DISPATCH_ENABLED=True)
class DispatchAnalyticsTests(TestCase):
    def test_demo_is_not_in_analytics_or_sitemap(self):
        result = self.client.get(
            reverse("dispatch-demo") + "?utm_source=test", HTTP_USER_AGENT="Mozilla/5.0"
        )
        self.assertEqual(result.status_code, 200)
        self.assertFalse(VisitLog.objects.exists())
        self.assertNotContains(self.client.get("/sitemap.xml"), "/labs/dispatch/")


@override_settings(PORTFOLIO_READY_LOCALES=frozenset(LANGUAGES))
class DispatchReleaseIsolationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio_registry", verbosity=0)

    def test_feature_matrix_does_not_change_legacy_demo_gates(self):
        for dispatch_on, demos_on, price_on in product((False, True), repeat=3):
            with (
                self.subTest(dispatch=dispatch_on, demos=demos_on, priceflow=price_on),
                override_settings(
                    PORTFOLIO_DISPATCH_ENABLED=dispatch_on,
                    PORTFOLIO_DEMOS_ENABLED=demos_on,
                    PORTFOLIO_PRICEFLOW_ENABLED=price_on,
                ),
            ):
                url = reverse("dispatch-demo")
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200 if dispatch_on else 404)
                for prefix in ("", "/en"):
                    meat = self.client.get(prefix + "/projects/meatbot-production-crm/")
                    price = self.client.get(prefix + "/projects/priceflow-ai/")
                    self.assertContains(meat, 'id="demo-meatbot"', count=int(demos_on))
                    self.assertContains(
                        price, 'id="demo-priceflow"', count=int(price_on and demos_on)
                    )
                    self.assertNotContains(meat, url)
                    self.assertNotContains(price, url)

    @override_settings(PORTFOLIO_DISPATCH_ENABLED=True)
    def test_locales_stay_routed_and_dispatch_is_not_advertised(self):
        url = reverse("dispatch-demo")
        for path in ("/", "/en/"):
            self.assertNotContains(self.client.get(path), url)
        for locale, tag in LANGUAGES.items():
            with self.subTest(locale=locale):
                root = self.client.get(f"/{locale}/")
                case = self.client.get(f"/{locale}/projects/priceflow-ai/")
                for response in (root, case):
                    self.assertEqual(response["Content-Language"], tag)
                    self.assertNotContains(response, url)
                    self.assertContains(response, "data-choose-language=", count=7)
        self.assertRedirects(
            self.client.get("/", HTTP_ACCEPT_LANGUAGE="es-MX,ru;q=0.5"), "/es/"
        )
        self.assertNotContains(self.client.get("/sitemap.xml"), url)
