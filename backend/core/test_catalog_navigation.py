"""Public URL and fallback coverage for searching and filtering projects."""

from django.core.management import call_command
from django.test import TestCase, override_settings

from .models import Project


class CatalogNavigationTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio_registry", verbosity=0)
        Project.objects.create(
            slug="unpublished-shopi",
            title_ru="Shopi черновик",
            title_en="Shopi draft",
            status=Project.Status.DRAFT,
        )

    def test_existing_split_and_real_category_remain_accessible_natively(self):
        featured = self.client.get("/projects/").context["selected"]
        archive = self.client.get("/work/").context["selected"]
        self.assertEqual(len(featured) + len(archive), 26)
        self.assertTrue(all(item["featured"] for item in featured))
        self.assertTrue(all(not item["featured"] for item in archive))
        page = self.client.get("/projects/", {"category": "ai"})
        self.assertContains(page, 'href="/projects/?category=ai" aria-current="page"')
        self.assertContains(page, 'method="get" role="search"')
        self.assertTrue(page.context["selected"])
        self.assertTrue(
            all("ai" in item["categories"] for item in page.context["selected"])
        )

    def test_search_crosses_sections_and_matches_both_published_titles(self):
        for prefix in ("", "/en"):
            for path in ("/projects/", "/work/"):
                with self.subTest(prefix=prefix, path=path):
                    response = self.client.get(prefix + path, {"q": " shopi "})
                    self.assertContains(response, 'value="shopi"')
                    self.assertEqual(
                        [item["id"] for item in response.context["selected"]], ["shopi"]
                    )
                    self.assertNotContains(response, "unpublished-shopi")
                    self.assertContains(
                        response, 'href="' + prefix + '/projects/shopi/"'
                    )
            category = self.client.get(
                prefix + "/projects/", {"q": "Shopi", "category": "ai"}
            )
            self.assertEqual(category.context["selected"], [])
            self.assertContains(category, 'class="catalog-empty"')

    @override_settings(PORTFOLIO_READY_LOCALES={"es", "de", "fr", "zh-hans", "pt-br"})
    def test_language_links_keep_query_and_category_but_canonical_does_not(self):
        response = self.client.get(
            "/en/projects/", {"q": "Bitrix24", "category": "ai", "unrelated": "discard"}
        )
        self.assertEqual(
            response.context["language_url"], "/projects/?category=ai&q=Bitrix24"
        )
        self.assertEqual(
            response.context["canonical"], "https://rexileer.tech/en/projects/"
        )
        html = response.content.decode()
        self.assertIn('href="/projects/?category=ai&amp;q=Bitrix24"', html)
        self.assertIn('href="/en/projects/?category=ai&amp;q=Bitrix24"', html)
        self.assertNotIn("discard", html)
        self.assertTrue(response.context["selected"])

    def test_search_input_is_bounded_and_unknown_filters_are_discarded(self):
        response = self.client.get(
            "/projects/", {"q": "<script>django" + "X" * 100, "category": "unknown"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertLessEqual(len(response.context["catalog_query"]), 80)
        self.assertNotIn("<", response.context["catalog_query"])
        self.assertEqual(response.context["catalog_category"], "")
        self.assertNotContains(response, 'value="unknown"')
        self.assertNotContains(response, 'value="<script>')

    def test_text_search_does_not_affect_project_details_or_contacts(self):
        response = self.client.get("/projects/priceflow-ai/", {"q": "unique-marker"})
        self.assertNotContains(response, "unique-marker")
        self.assertNotContains(response, 'id="catalog-query"')
        self.assertContains(response, 'id="contact"')
        self.assertContains(response, 'id="screens"')
