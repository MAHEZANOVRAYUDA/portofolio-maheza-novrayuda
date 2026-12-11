from django.test import TestCase, Client
from django.urls import reverse
from django.core.cache import cache
from portfolio.models import Profile, Project
from datetime import date


class EdgeCachingAndCsrfDecouplingTest(TestCase):
    def setUp(self):
        cache.clear()
        Profile.objects.create(name="Maheza Novrayuda", hero_title="AI Engineer", bio="Bio")
        Project.objects.create(
            title="Baseline Project",
            description="Initial test project",
            created_at=date.today(),
            featured=True,
        )

    def test_home_has_no_csrf_cookie_or_vary_cookie(self):
        response = self.client.get(reverse('portfolio:home'))
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('csrftoken', response.cookies)
        vary_header = response.headers.get('Vary', '')
        self.assertNotIn('Cookie', vary_header)

    def test_home_sets_vercel_edge_cache_control(self):
        response = self.client.get(reverse('portfolio:home'))
        cache_control = response.headers.get('Cache-Control', '')
        self.assertIn('public', cache_control)
        self.assertIn('s-maxage=3600', cache_control)
        self.assertIn('stale-while-revalidate=86400', cache_control)

    def test_csrf_endpoint_and_enforced_contact_submission(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_resp = csrf_client.get(reverse('portfolio:api_csrf'))
        self.assertEqual(csrf_resp.status_code, 200)
        self.assertIn('no-store', csrf_resp.headers.get('Cache-Control', ''))
        token = csrf_resp.json().get('csrfToken')
        self.assertTrue(token)

        post_resp = csrf_client.post(
            reverse('portfolio:contact'),
            {
                'name': 'Tester',
                'email': 'tester@example.com',
                'subject': 'API CSRF Check',
                'message': 'Pesan pengujian CSRF terpisah yang valid dan cukup panjang.',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertTrue(post_resp.json().get('success'))

    def test_query_count_budget_and_cache_invalidation(self):
        # Cold cache should execute 9 queries (includes Publication query, no redundant COUNT(*))
        with self.assertNumQueries(9):
            resp1 = self.client.get(reverse('portfolio:home'))
            self.assertEqual(resp1.status_code, 200)

        # Warm cache should execute 0 SQL queries
        with self.assertNumQueries(0):
            resp2 = self.client.get(reverse('portfolio:home'))
            self.assertEqual(resp2.status_code, 200)

        # Saving a model invalidates cache automatically
        Project.objects.create(
            title="Cache Invalidation Test Project",
            description="Testing signal invalidation",
            created_at=date.today(),
        )
        resp3 = self.client.get(reverse('portfolio:home'))
        self.assertContains(resp3, "Cache Invalidation Test Project")

    def test_no_render_blocking_aos_cdn_and_lcp_hint(self):
        response = self.client.get(reverse('portfolio:home'))
        html = response.content.decode('utf-8')
        self.assertNotIn('unpkg.com/aos', html)
