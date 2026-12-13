"""Compound search against existing authored public case metadata."""

from django.core.management import call_command
from django.test import TestCase


class CatalogQueryContextTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio_registry", verbosity=0)

    def case_ids(self, prefix, query, **params):
        response = self.client.get(prefix + "/projects/", {"q": query, **params})
        self.assertEqual(response.status_code, 200)
        return [item["id"] for item in response.context["selected"]]

    def test_compound_query_can_use_existing_description_or_home_discipline(self):
        for prefix in ("", "/en"):
            with self.subTest(prefix=prefix):
                self.assertEqual(
                    self.case_ids(prefix, "Bitrix24 CRM"), ["ai-consultant-bitrix-rag"]
                )
                self.assertEqual(
                    self.case_ids(prefix, "CRM Битрикс 24"),
                    ["ai-consultant-bitrix-rag"],
                )
                self.assertEqual(
                    self.case_ids(prefix, "PriceFlow Excel"), ["priceflow-ai"]
                )
                ids = self.case_ids(prefix, "API CRM")
                self.assertIn("mini-crm-lead-distribution", ids)
                self.assertIn("ai-consultant-bitrix-rag", ids)
                self.assertEqual(ids, self.case_ids(prefix, "CRM API"))

    def test_words_must_still_match_in_one_project_and_keep_category(self):
        for prefix in ("", "/en"):
            with self.subTest(prefix=prefix):
                self.assertEqual(self.case_ids(prefix, "Bitrix24 Stripe"), [])
                self.assertEqual(self.case_ids(prefix, "Bitirx24 CRM"), [])
                self.assertEqual(
                    self.case_ids(prefix, "Bitrix24 CRM", category="telegram"), []
                )
                self.assertEqual(
                    self.case_ids(prefix, "Битрикс24 CRM", category="ai"),
                    ["ai-consultant-bitrix-rag"],
                )
