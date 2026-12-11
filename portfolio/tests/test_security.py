from datetime import date
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from portfolio.forms import ContactForm
from portfolio.models import Profile, Project, Skill


class SecurityHeadersAndLinksTest(TestCase):
    def setUp(self):
        cache.clear()
        Profile.objects.create(name="Maheza Novrayuda", hero_title="AI Engineer", bio="Bio")
        self.project = Project.objects.create(
            title="Secure Project",
            description="Testing security headers and link attributes.",
            github_link="https://github.com/MAHEZANOVRAYUDA/secure-project",
            demo_link="https://example.streamlit.app",
            created_at=date.today(),
        )

    def test_csp_and_permissions_policy_headers_present(self):
        response = self.client.get(reverse('portfolio:home'))
        self.assertEqual(response.status_code, 200)
        csp = response.headers.get('Content-Security-Policy', '')
        self.assertIn("default-src 'self'", csp)
        self.assertIn("script-src 'self'", csp)
        self.assertNotIn("'unsafe-inline'", csp.split("script-src")[1].split(";")[0])
        self.assertIn("object-src 'none'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn("camera=()", response.headers.get('Permissions-Policy', ''))

    def test_project_detail_external_links_have_noopener_noreferrer(self):
        response = self.client.get(reverse('portfolio:project_detail', args=[self.project.slug]))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertIn('href="https://example.streamlit.app" target="_blank" rel="noopener noreferrer"', html)
        self.assertIn('href="https://github.com/MAHEZANOVRAYUDA/secure-project" target="_blank" rel="noopener noreferrer"', html)

    def test_about_and_projects_have_no_inline_executable_scripts(self):
        for route_name in ['portfolio:home', 'portfolio:about', 'portfolio:projects']:
            resp = self.client.get(reverse(route_name))
            html = resp.content.decode('utf-8')
            # Only application/ld+json script tag is permitted inline
            self.assertNotIn('<script>', html)


class ContactValidationAndRateLimitTest(TestCase):
    def setUp(self):
        cache.clear()
        Profile.objects.create(name="Maheza Novrayuda", hero_title="AI Engineer", bio="Bio")

    def test_contact_form_rejects_short_and_oversized_messages(self):
        short_form = ContactForm(data={
            'name': 'Budi',
            'email': 'budi@example.com',
            'message': 'Hi',
        })
        self.assertFalse(short_form.is_valid())
        self.assertIn('message', short_form.errors)

        long_form = ContactForm(data={
            'name': 'Budi',
            'email': 'budi@example.com',
            'message': 'A' * 3001,
        })
        self.assertFalse(long_form.is_valid())
        self.assertIn('message', long_form.errors)

    def test_contact_rate_limit_returns_429_problem_json(self):
        url = reverse('portfolio:contact')
        payload = {
            'name': 'Tester Rate',
            'email': 'rate@example.com',
            'subject': 'Uji Rate Limit',
            'message': 'Ini adalah pesan valid untuk menguji batas laju permintaan.',
        }
        headers = {
            'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest',
            'HTTP_X_FORWARDED_FOR': '203.0.113.42, 10.0.0.1',
        }
        for _ in range(5):
            resp = self.client.post(url, payload, **headers)
            self.assertEqual(resp.status_code, 200)

        blocked_resp = self.client.post(url, payload, **headers)
        self.assertEqual(blocked_resp.status_code, 429)
        self.assertEqual(blocked_resp.headers.get('Content-Type'), 'application/problem+json')
        body = blocked_resp.json()
        self.assertEqual(body.get('status'), 429)
        self.assertIn('detail', body)


class UploadValidatorTest(TestCase):
    def test_skill_rejects_raw_svg_upload(self):
        svg_file = SimpleUploadedFile('xss.svg', b'<svg><script>alert(1)</script></svg>', content_type='image/svg+xml')
        skill = Skill(name='XSS', icon=svg_file, category=Skill.Category.LANGUAGES)
        with self.assertRaises(ValidationError):
            skill.full_clean()

    def test_project_image_rejects_oversized_upload(self):
        big_png = SimpleUploadedFile('huge.png', b'\x89PNG\r\n\x1a\n' + (b'0' * (5 * 1024 * 1024 + 10)), content_type='image/png')
        project = Project(title='Huge Img', description='Desc', image=big_png, created_at=date.today())
        with self.assertRaises(ValidationError):
            project.full_clean()
