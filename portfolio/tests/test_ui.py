from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse


class CraftsmanUIAndAccessibilityTest(TestCase):
    def setUp(self):
        cache.clear()
        call_command('seed_profile')

    def test_publications_section_and_jsonld_rendered(self):
        resp = self.client.get(reverse('portfolio:home'))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        self.assertIn('id="publications"', html)
        self.assertIn('10.35134/komtekinfo.v10i4.720', html)
        self.assertIn('10.35134/komtekinfo.v11i3.721', html)
        self.assertIn('"@type": "ScholarlyArticle"', html)
        self.assertNotIn('SINTA', html.upper())

    def test_domain_filter_tabs_have_aria_tab_semantics_and_empty_state(self):
        resp = self.client.get(reverse('portfolio:home'))
        html = resp.content.decode('utf-8')
        self.assertIn('role="tab"', html)
        self.assertIn('aria-selected="true"', html)
        self.assertIn('data-filter="cv_edge"', html)
        self.assertIn('id="project-search"', html)
        self.assertIn('id="projects-empty-state"', html)

    def test_dynamic_experience_count_not_hardcoded(self):
        resp = self.client.get(reverse('portfolio:home'))
        html = resp.content.decode('utf-8')
        self.assertIn('8 Pengalaman Riset, Industri &amp; Kepemimpinan', html)

    def test_footer_social_links_meet_44px_touch_target(self):
        resp = self.client.get(reverse('portfolio:home'))
        html = resp.content.decode('utf-8')
        self.assertIn('w-11 h-11 rounded-xl', html)
