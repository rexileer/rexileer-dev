"""Run with the patched Django repo's test runner; uses its normal test database."""

import re

from django.core.management import call_command
from django.test import TestCase, override_settings

CASE = ("/projects/meatbot-production-crm/", "/en/projects/meatbot-production-crm/")
OTHER = (
    "/",
    "/en/",
    "/projects/",
    "/en/projects/",
    "/projects/priceflow-ai/",
    "/en/projects/priceflow-ai/",
)
PREFIX = "/_case-demo/meatbot/v1/"
FILES = ("meatbot-native.css", "meatbot-native.js")


def stable_markup(response):
    # Django intentionally changes the masking of the same CSRF cookie on each response.
    return re.sub(
        rb'(<meta name="csrf-token" content=")[^"]+', rb"\1{masked}", response.content
    )


class NativeMeatbotIntegration(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio_registry", verbosity=0)

    @override_settings(PORTFOLIO_PRICEFLOW_ENABLED=False)
    def test_gate_and_rollback_through_real_serve_page(self):
        with override_settings(PORTFOLIO_DEMOS_ENABLED=False):
            prior = {
                path: stable_markup(self.client.get(path)) for path in CASE + OTHER
            }
            for path in CASE:
                self.assertNotIn(b"demo-meatbot", prior[path])
            for name in FILES:
                self.assertEqual(self.client.get(PREFIX + name).status_code, 404)
        with override_settings(PORTFOLIO_DEMOS_ENABLED=True):
            for lang, path, label in zip(("ru", "en"), CASE, ("Попробовать", "Try it")):
                reply = self.client.get(path)
                self.assertEqual(reply.status_code, 200)
                self.assertEqual(reply["Content-Language"], lang)
                self.assertIn("no-store", reply["Cache-Control"])
                html = reply.content.decode()
                self.assertEqual(html.count('id="demo-meatbot"'), 1)
                self.assertIn('href="#demo-meatbot">' + label + "</a>", html)
                self.assertIn(
                    f'id="demo-meatbot" class="mb-native" lang="{lang}"', html
                )
                self.assertLess(
                    html.index('class="study-system"'), html.index('id="demo-meatbot"')
                )
                self.assertLess(
                    html.index('id="demo-meatbot"'),
                    html.index('class="study-handover"'),
                )
                self.assertIn("data-study-viewer", html)
                for name in FILES:
                    self.assertEqual(html.count(PREFIX + name), 1)
            for path in OTHER:
                self.assertEqual(
                    stable_markup(self.client.get(path)), prior[path], path
                )
            for name, mime in zip(FILES, ("text/css", "text/javascript")):
                response = self.client.get(PREFIX + name)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response["Content-Type"].startswith(mime))
                self.assertIn("no-store", response["Cache-Control"])
                self.assertEqual(self.client.head(PREFIX + name).content, b"")
                self.assertEqual(self.client.get("/assets/" + name).status_code, 404)
            self.assertEqual(
                self.client.get(PREFIX + "unexpected.css").status_code, 404
            )
        with override_settings(PORTFOLIO_DEMOS_ENABLED=False):
            for path in CASE + OTHER:
                self.assertEqual(
                    stable_markup(self.client.get(path)), prior[path], path
                )
            for name in FILES:
                self.assertEqual(self.client.get(PREFIX + name).status_code, 404)
                self.assertEqual(self.client.head(PREFIX + name).status_code, 404)
