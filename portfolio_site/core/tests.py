from html.parser import HTMLParser
from unittest.mock import patch
from uuid import uuid4

from django.core.files.uploadedfile import SimpleUploadedFile
from django.template.loader import get_template
from django.test import RequestFactory, TestCase, override_settings

from core.models import ContactMessage, Internship, Project, SiteProfile


PROJECT_FIXTURES = (
    ("AI Smart Emergency Communication System", "https://emergency-r77c.vercel.app/"),
    ("AI Career Guidance", "https://ai-carrer-ashen.vercel.app/"),
    ("Spend Wise - Expense Tracker", "https://expense-tracker-ochre-beta-94.vercel.app/"),
    ("Weather API Application", "https://weather-api-smoky-three.vercel.app/"),
    ("Memory Card Game", "https://memory-card-game-xi.vercel.app/"),
    ("Agriculture Information Website", "https://agriculture-dun.vercel.app/"),
)


class AnchorTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.current_link = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current_link = {**dict(attrs), "text": ""}

    def handle_data(self, data):
        if self.current_link is not None:
            self.current_link["text"] += data

    def handle_endtag(self, tag):
        if tag == "a" and self.current_link is not None:
            self.current_link["text"] = " ".join(self.current_link["text"].split())
            self.links.append(self.current_link)
            self.current_link = None


@override_settings(ROOT_URLCONF="core.test_urls", DEBUG=True)
class PortfolioSmokeTests(TestCase):
    def setUp(self):
        super().setUp()
        self.profile = SiteProfile.objects.create(pk=1, name="Divyasri Pilla")
        file_name = f"resume-{uuid4().hex}.pdf"
        self.profile.resume.save(
            file_name,
            SimpleUploadedFile("resume.pdf", b"%PDF-1.4\nportfolio smoke test\n%%EOF", content_type="application/pdf"),
        )
        self.addCleanup(self.profile.resume.storage.delete, self.profile.resume.name)
        for title, url in PROJECT_FIXTURES:
            Project.objects.create(title=title, description="Project smoke test", live_url=url)

    def get_homepage(self):
        return self.client.get("/", HTTP_HOST="127.0.0.1")

    def test_live_project_links_show_names_and_never_raw_urls(self):
        response = self.get_homepage()
        self.assertEqual(response.status_code, 200)
        parser = AnchorTextParser()
        parser.feed(response.content.decode(response.charset))

        for project in Project.objects.all():
            if not project.live_url:
                continue
            matches = [link for link in parser.links if link.get("href") == project.live_url and link["text"] == project.title]
            self.assertTrue(matches, f"Missing named live link for {project.title}")
            self.assertTrue(any(link.get("target") == "_blank" for link in matches))
            self.assertTrue(any("noopener" in link.get("rel", "") and "noreferrer" in link.get("rel", "") for link in matches))
            self.assertTrue(any(link.get("title") == "Open live project" for link in matches))
            self.assertTrue(any(link.get("aria-label") == f"Open {project.title} live site (opens in a new tab)" for link in matches))

        raw_url_links = [link["text"] for link in parser.links if link["text"].lower().startswith(("http://", "https://"))]
        self.assertEqual(raw_url_links, [])

    def test_resume_media_is_served_as_pdf_and_popup_is_rendered(self):
        response = self.get_homepage()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="tpl-resume"')
        self.assertContains(response, "Last updated")
        self.assertContains(response, "Divyasri_Pilla_Resume.pdf")

        media_response = self.client.get(self.profile.resume.url, HTTP_HOST="127.0.0.1")
        self.assertEqual(media_response.status_code, 200, self.profile.resume.path)
        self.assertEqual(media_response["Content-Type"], "application/pdf")
        media_response.close()

    def test_missing_resume_returns_none_and_hides_resume_actions(self):
        self.profile.resume = "resume/missing.pdf"
        self.profile.save(update_fields=["resume"])
        self.assertIsNone(self.profile.resume_updated)
        response = self.get_homepage()
        self.assertContains(response, "Resume coming soon")
        self.assertNotContains(response, "resume-hero-control")
        self.assertNotContains(response, "resume-nav-control")
        self.assertNotContains(response, "resume-banner-control")

    def test_hero_opening_screen_internships_and_social_metadata(self):
        Internship.objects.create(
            role="Python Full Stack Developer Intern",
            company="Datavalley",
            period="2026-present",
            tech_stack="Python, Django",
        )
        response = self.get_homepage()

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="opening-screen"')
        self.assertContains(response, 'aria-label="Divyasri Pilla"')
        self.assertContains(response, "Divyasri")
        self.assertContains(response, "Pilla")
        self.assertNotContains(response, 'class="intern-card"')
        self.assertContains(response, 'id="internships"')
        self.assertContains(response, 'data-nav-link="internships"')
        self.assertContains(response, "2026-present")
        self.assertContains(response, "Python Full Stack Developer Intern")
        self.assertNotContains(response, "float-tech")
        self.assertNotContains(response, "portrait-ring")
        self.assertRegex(response.content.decode(response.charset), r'property="og:image"\s+content="https?://[^\"]+/static/img/og-default.jpg"')
        self.assertContains(response, "data:image/svg+xml")
        self.assertNotContains(response, "phone")

    def test_branded_404_uses_existing_page_shell(self):
        request = RequestFactory().get("/missing-phase-b-page/", HTTP_HOST="127.0.0.1")
        html = get_template("404.html").render({"request": request})
        self.assertIn("404", html)
        self.assertIn("Back to portfolio", html)

    def test_project_slugs_are_generated_and_unique(self):
        first = Project.objects.create(title="Slug Collision Project", description="Test")
        second = Project.objects.create(title="Slug Collision Project", description="Test")
        self.assertEqual(first.slug, "slug-collision-project")
        self.assertNotEqual(first.slug, second.slug)
        self.assertEqual(Project.objects.values("slug").distinct().count(), Project.objects.count())

    def test_command_palette_contains_database_sections_and_projects(self):
        response = self.get_homepage()
        self.assertContains(response, 'id="command-palette"')
        self.assertContains(response, 'id="command-palette-data"')
        self.assertContains(response, 'data-palette-open')
        self.assertContains(response, 'data-theme-toggle')
        self.assertContains(response, 'class="skip-link"')
        palette_data = response.context["palette_data"]
        self.assertEqual(len(palette_data["sections"]), 12)
        self.assertEqual(len(palette_data["projects"]), len(PROJECT_FIXTURES))
        self.assertTrue(all(project["slug"] for project in palette_data["projects"]))

    @override_settings(
        CONTACT_RECEIVER_EMAIL="owner@example.com",
        DEFAULT_FROM_EMAIL="portfolio@example.com",
        EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
        EMAIL_HOST_USER="owner@example.com",
        EMAIL_HOST_PASSWORD="test-only-password",
    )
    def test_contact_reports_sent_only_when_owner_email_is_sent(self):
        form_data = {"name": "Visitor", "email": "visitor@example.com", "message": "Hello"}
        with patch("core.views.EmailMessage") as email_message:
            email_message.return_value.send.side_effect = [1, 1]
            response = self.client.post("/contact/", form_data, HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["email_sent"])
        self.assertEqual(ContactMessage.objects.count(), 1)
        owner_email = email_message.call_args_list[0].kwargs
        self.assertEqual(owner_email["subject"], "New portfolio message from Visitor")
        self.assertEqual(owner_email["to"], ["owner@example.com"])
        self.assertEqual(owner_email["reply_to"], ["visitor@example.com"])

    @override_settings(
        CONTACT_RECEIVER_EMAIL="owner@example.com",
        DEFAULT_FROM_EMAIL="portfolio@example.com",
        EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
        EMAIL_HOST_USER="owner@example.com",
        EMAIL_HOST_PASSWORD="test-only-password",
    )
    def test_contact_saves_message_and_reports_failure_if_email_fails(self):
        form_data = {"name": "Visitor", "email": "visitor@example.com", "message": "Hello"}
        with self.assertLogs("core.views", level="ERROR"), patch(
            "core.views.EmailMessage.send", side_effect=OSError("SMTP unavailable")
        ):
            response = self.client.post("/contact/", form_data, HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["email_sent"])
        self.assertIn("saved", response.json()["message"])
        self.assertEqual(ContactMessage.objects.count(), 1)

    @override_settings(
        CONTACT_RECEIVER_EMAIL="owner@example.com",
        DEFAULT_FROM_EMAIL="portfolio@example.com",
        EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend",
    )
    def test_console_backend_is_not_reported_as_email_delivery(self):
        form_data = {"name": "Visitor", "email": "visitor@example.com", "message": "Hello"}
        with self.assertLogs("core.views", level="ERROR") as captured:
            response = self.client.post("/contact/", form_data, HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["email_sent"])
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertTrue(any("RuntimeError" in record for record in captured.output))
