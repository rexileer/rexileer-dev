"""Exercise R1 MeatBot plus the independent PriceFlow switch in the real Django app."""

import re

from django.core.management import call_command
from django.test import TestCase, override_settings

PRICE = "/projects/priceflow-ai/"
MEAT = "/projects/meatbot-production-crm/"
PRICE_ASSETS = "/_case-demo/priceflow/v1/"
MEAT_ASSETS = "/_case-demo/meatbot/v1/"
PRICE_FILES = ["priceflow-native.css", "priceflow-native.js"]
MEAT_FILES = ["meatbot-native.css", "meatbot-native.js"]
UNRELATED = (
    "/",
    "/en/",
    "/projects/",
    "/projects/payment-broadcast-bot/",
    "/styles.css",
    "/script.js",
)


def stable(response):
    return re.sub(
        rb'(<meta name="csrf-token" content=")[^"]+', rb"\1{masked}", response.content
    )


class NativePriceflowIntegration(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio_registry", verbosity=0)

    def verify_asset_pair(self, prefix, names, expected):
        for name, mime in zip(names, ["text/css", "text/javascript"]):
            url = prefix + name
            get = self.client.get(url)
            head = self.client.head(url)
            self.assertEqual(get.status_code, expected, url)
            self.assertEqual(head.status_code, expected, url)
            self.assertEqual(head.content, b"")
            self.assertIn("no-store", get["Cache-Control"])
            if expected == 200:
                self.assertTrue(get["Content-Type"].startswith(mime), url)
                self.assertEqual(get["X-Content-Type-Options"], "nosniff")
                self.assertEqual(int(head["Content-Length"]), len(get.content))
                self.assertEqual(self.client.post(url).status_code, 405)

    def verify_case(self, path, anchor, title, present):
        response = self.client.get(path)
        lang = "en" if path.startswith("/en/") else "ru"
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Language"], lang)
        text = response.content.decode()
        self.assertEqual(text.count('id="' + anchor + '"'), int(present))
        self.assertEqual(text.count('href="#' + anchor + '"'), int(present))
        self.assertIn("data-study-viewer", text)
        if present:
            self.assertIn(title, text)
            self.assertIn(
                'href="#'
                + anchor
                + '">'
                + (
                    {"ru": "Сверить строку прайса", "en": "Match a price list row"}[
                        lang
                    ]
                    if anchor == "demo-priceflow"
                    else ("Try it" if lang == "en" else "Попробовать")
                )
                + "</a>",
                text,
            )
            self.assertNotRegex(
                text,
                r'<a[^>]+(?:data-event[^>]+href="#'
                + anchor
                + '|href="#'
                + anchor
                + r'"[^>]+data-event)',
            )
            self.assertLess(
                text.index('class="study-system"'), text.index('id="' + anchor + '"')
            )
            self.assertLess(
                text.index('id="' + anchor + '"'), text.index('class="study-handover"')
            )
        return response

    def test_flag_matrix_and_independent_rollback(self):
        for global_on, price_on in (
            (False, False),
            (False, True),
            (True, False),
            (True, True),
            (True, False),
        ):
            with (
                self.subTest(global_on=global_on, price_on=price_on),
                override_settings(
                    PORTFOLIO_DEMOS_ENABLED=global_on,
                    PORTFOLIO_PRICEFLOW_ENABLED=price_on,
                ),
            ):
                effective = global_on and price_on
                for prefix, title in (
                    ("", "На тестовых данных"),
                    ("/en", "Sample data"),
                ):
                    meat = self.verify_case(
                        prefix + MEAT,
                        "demo-meatbot",
                        "Interactive simulation"
                        if prefix
                        else "Интерактивная симуляция",
                        global_on,
                    )
                    price = self.verify_case(
                        prefix + PRICE, "demo-priceflow", title, effective
                    )
                    self.assertIn("no-store", price["Cache-Control"])
                    self.assertNotIn(b"demo-priceflow", meat.content)
                    self.assertNotIn(b"demo-meatbot", price.content)
                    for name in PRICE_FILES:
                        self.assertEqual(
                            price.content.count((PRICE_ASSETS + name).encode()),
                            int(effective),
                        )
                        self.assertNotIn(name.encode(), meat.content)
                self.verify_asset_pair(
                    PRICE_ASSETS, PRICE_FILES, 200 if effective else 404
                )
                self.verify_asset_pair(
                    MEAT_ASSETS, MEAT_FILES, 200 if global_on else 404
                )
                self.assertEqual(
                    self.client.get(PRICE_ASSETS + "not-allowed").status_code, 404
                )
                self.assertEqual(
                    self.client.get(PRICE_ASSETS + "%2e%2e%2fpriceflow.py").status_code,
                    404,
                )
                self.assertEqual(
                    self.client.get("/assets/priceflow-native.js").status_code, 404
                )

    @override_settings(PORTFOLIO_DEMOS_ENABLED=True, PORTFOLIO_PRICEFLOW_ENABLED=True)
    def test_fragment_and_no_script_state_support_native_controls(self):
        for prefix in ("", "/en"):
            with self.subTest(prefix=prefix):
                page = self.client.get(prefix + PRICE)
                self.assertContains(
                    page,
                    'data-pf-demo tabindex="-1" aria-labelledby="demo-priceflow-title"',
                )
                self.assertContains(page, 'type="radio" name="pf-native-pack"', count=2)
                self.assertContains(page, "data-pf-choices disabled")
                self.assertContains(page, "data-pf-reset disabled")
                self.assertContains(page, "data-pf-download disabled")
                self.assertContains(
                    page, 'data-pf-report role="status" aria-atomic="true"'
                )
                self.assertContains(page, "<noscript>")

    @override_settings(
        PORTFOLIO_DEMOS_ENABLED=True,
        PORTFOLIO_READY_LOCALES={"zh-hans", "es", "pt-br", "fr", "de"},
    )
    def test_unrelated_pages_and_meatbot_markup_unchanged(self):
        paths = (
            UNRELATED
            + (MEAT, "/en" + MEAT)
            + tuple(
                f"/{locale}{path}"
                for locale in ("zh-hans", "es", "pt-br", "fr", "de")
                for path in ("/", PRICE, MEAT)
            )
        )
        with override_settings(PORTFOLIO_PRICEFLOW_ENABLED=False):
            off = {path: stable(self.client.get(path)) for path in paths}
        with override_settings(PORTFOLIO_PRICEFLOW_ENABLED=True):
            for path in paths:
                self.assertEqual(stable(self.client.get(path)), off[path], path)
