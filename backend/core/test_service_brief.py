"""The services checklist is reading and navigation only."""

from django.test import TestCase


class ServiceBriefTests(TestCase):
    examples = {
        "/services/": (
            "короткий пример с вымышленными данными",
            "small example with dummy data",
        ),
        "/services/python-backend/": (
            "Пример запроса и ответа с вымышленными значениями",
            "An example request and response with dummy values",
        ),
        "/services/telegram-bots/": (
            "скриншот без имён и номеров телефонов",
            "screenshot with names and phone numbers removed",
        ),
        "/services/parsers-automation/": (
            "одна примерная строка с нужными полями",
            "one sample row showing the fields you need",
        ),
        "/services/ai-rag/": (
            "короткий обезличенный отрывок",
            "a short anonymized excerpt",
        ),
    }

    def test_list_and_details_have_local_preparation_and_preserve_contact_routes(self):
        for path, pair in self.examples.items():
            for n, prefix in enumerate(("", "/en")):
                with self.subTest(path=prefix + path):
                    response = self.client.get(prefix + path, HTTP_DNT="1")
                    self.assertContains(response, pair[n])
                    self.assertContains(
                        response,
                        'class="button secondary service-brief-link" href="#contact"',
                    )
                    self.assertContains(
                        response,
                        'id="contact" tabindex="-1" aria-labelledby="contact-title"',
                    )
                    self.assertContains(response, 'id="contact-title"', count=1)
                    self.assertContains(
                        response,
                        (
                            "Для начала достаточно описания. Не присылайте пароли"
                            if n == 0
                            else "A description is enough to start. Leave out passwords"
                        ),
                    )
                    self.assertContains(
                        response, 'href="mailto:grebenkin.d.s.work@gmail.com"'
                    )
                    self.assertContains(response, 'href="https://t.me/rexileer"')
                    html = response.content.decode()
                    region = html.split('<div class="contact-lead service-brief">', 1)[
                        1
                    ].split("</div>", 1)[0]
                    self.assertNotRegex(
                        region, r"<form|<input|<textarea|data-event|https?://|mailto:"
                    )

    def test_other_contact_sections_do_not_gain_the_service_brief(self):
        for path in ("/", "/en/", "/projects/", "/en/projects/"):
            with self.subTest(path=path):
                response = self.client.get(path, HTTP_DNT="1")
                self.assertNotContains(response, "service-brief-link")
                self.assertNotContains(response, "contact-lead service-brief")

    def test_fragment_enhancement_is_limited_to_matched_service_details(self):
        asset = "/assets/js/service-contact-language.js?v=1"
        for path in self.examples:
            if path == "/services/":
                continue
            for prefix, alternate in (("", "/en"), ("/en", "")):
                with self.subTest(path=prefix + path):
                    response = self.client.get(prefix + path, HTTP_DNT="1")
                    self.assertContains(response, asset, count=1)
                    self.assertContains(
                        response, f'data-service-contact-alternate="{alternate + path}"'
                    )
                    self.assertContains(response, f'href="{alternate + path}"')
                    self.assertNotContains(
                        response, f'href="{alternate + path}#contact"'
                    )
        for path in (
            "/",
            "/en/",
            "/services/",
            "/en/services/",
            "/projects/",
            "/en/work/",
        ):
            with self.subTest(path=path):
                response = self.client.get(path, HTTP_DNT="1")
                self.assertNotContains(response, asset)
                self.assertNotContains(response, "data-service-contact-alternate")
