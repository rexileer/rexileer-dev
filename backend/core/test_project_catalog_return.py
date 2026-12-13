"""Both project tiers return to a catalog where their card can be found."""

from django.core.management import call_command
from django.test import TestCase


class ProjectCatalogReturnTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio_registry", verbosity=0)

    def test_return_link_uses_project_publication_tier_and_language(self):
        for prefix in ("", "/en"):
            for slug, catalog in (
                ("priceflow-ai", "/projects/"),
                ("auto-listings-parser", "/work/"),
            ):
                with self.subTest(prefix=prefix, case=slug):
                    route = f"{prefix}/projects/{slug}/"
                    case = self.client.get(route, {"next": "https://example.invalid/"})
                    self.assertContains(
                        case, f'class="study-back" href="{prefix}{catalog}"'
                    )
                    self.assertNotContains(case, "example.invalid")
                    listing = self.client.get(prefix + catalog)
                    self.assertContains(listing, f'href="{route}"')
                    self.assertIn(
                        slug, [row["id"] for row in listing.context["selected"]]
                    )
