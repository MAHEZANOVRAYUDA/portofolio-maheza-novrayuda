from datetime import date
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from portfolio.models import ContactMessage, Profile, Project, Publication


class PublicationAndSlugRoutingTest(TestCase):
    def setUp(self):
        cache.clear()
        Profile.objects.create(name="Maheza Novrayuda", hero_title="Research Assistant", bio="Bio")
        self.project = Project.objects.create(
            title="AeroGuard Galodo",
            description="Edge-AI disaster assessment.",
            domain_category=Project.DomainCategory.CV_EDGE,
            featured=True,
            created_at=date(2026, 12, 10),
        )
        self.publication = Publication.objects.create(
            title="Analisis Trade-Off Presisi Recall Modifikasi YOLOv8s",
            authors="Agung Ramadhanu, Maheza Novrayuda",
            journal="Jurnal KomtekInfo",
            pages="170-176",
            published_date=date(2026, 11, 9),
            doi="10.35134/komtekinfo.v10i4.720",
            url="https://doi.org/10.35134/komtekinfo.v10i4.720",
            index_badge="SINTA 3",
        )

    def test_publication_slug_and_absolute_url(self):
        self.assertTrue(self.publication.slug.startswith("analisis-trade-off"))
        self.assertEqual(self.project.get_absolute_url(), f"/projects/{self.project.slug}/")

    def test_legacy_pk_url_redirects_301_to_canonical_slug(self):
        slug_resp = self.client.get(reverse('portfolio:project_detail', kwargs={'slug': self.project.slug}))
        self.assertEqual(slug_resp.status_code, 200)

        legacy_resp = self.client.get(f"/projects/{self.project.pk}/")
        self.assertEqual(legacy_resp.status_code, 301)
        self.assertEqual(legacy_resp['Location'], f"/projects/{self.project.slug}/")


class RestApiContractTest(TestCase):
    def setUp(self):
        cache.clear()
        Profile.objects.create(name="Maheza Novrayuda", hero_title="AI & Data Engineer", bio="Bio")
        ContactMessage.objects.create(name="Private", email="priv@example.com", message="Secret msg")
        self.proj_cv = Project.objects.create(
            title="YOLOv8 UAV Detection",
            description="Micro object detection with P2 and CBAM.",
            domain_category=Project.DomainCategory.CV_EDGE,
            featured=True,
            created_at=date(2026, 11, 1),
        )
        self.proj_rag = Project.objects.create(
            title="ApexFin AI",
            description="Audit-ready Hybrid RAG Engine.",
            domain_category=Project.DomainCategory.GENAI_RAG,
            featured=False,
            created_at=date(2026, 10, 29),
        )
        Publication.objects.create(
            title="Evaluasi Keandalan Peta Saliensi Grad-CAM",
            authors="Agung Ramadhanu, Maheza Novrayuda",
            journal="Jurnal KomtekInfo",
            published_date=date(2026, 11, 2),
            doi="10.35134/komtekinfo.v11i3.721",
        )

    def test_health_endpoint(self):
        resp = self.client.get(reverse('portfolio:api_health'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['status'], 'ok')
        self.assertEqual(data['database'], 'connected')

    def test_profile_endpoint_excludes_private_messages(self):
        resp = self.client.get(reverse('portfolio:api_profile'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['name'], 'Maheza Novrayuda')
        self.assertIn('stats', data)
        self.assertNotIn('priv@example.com', resp.content.decode('utf-8'))

    def test_projects_api_filtering_and_rfc7807_validation(self):
        resp = self.client.get(reverse('portfolio:api_projects'), {'featured': 'true', 'category': 'cv_edge'})
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body['count'], 1)
        self.assertEqual(body['results'][0]['slug'], self.proj_cv.slug)

        bad_resp = self.client.get(reverse('portfolio:api_projects'), {'limit': '-5'})
        self.assertEqual(bad_resp.status_code, 400)
        self.assertEqual(bad_resp.headers.get('Content-Type'), 'application/problem+json')
        self.assertEqual(bad_resp.json()['status'], 400)

    def test_project_detail_api_not_found_returns_rfc7807(self):
        resp = self.client.get(reverse('portfolio:api_project_detail', kwargs={'slug': 'non-existent'}))
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(resp.headers.get('Content-Type'), 'application/problem+json')
        self.assertEqual(resp.json()['status'], 404)

    def test_publications_api(self):
        resp = self.client.get(reverse('portfolio:api_publications'))
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body['count'], 1)
        self.assertEqual(body['results'][0]['doi'], '10.35134/komtekinfo.v11i3.721')
