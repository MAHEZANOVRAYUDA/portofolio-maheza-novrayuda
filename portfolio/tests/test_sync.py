from django.core.management import call_command
from django.test import TestCase

from portfolio.models import Achievement, Experience, Profile, Project, Publication, Skill


class IdempotentPortfolioSyncTest(TestCase):
    def test_seed_profile_syncs_21_projects_and_2_publications_idempotently(self):
        call_command('seed_profile')
        call_command('seed_profile')

        self.assertEqual(Profile.objects.count(), 1)
        self.assertEqual(Publication.objects.count(), 2)
        self.assertEqual(Project.objects.count(), 21)
        self.assertEqual(Experience.objects.count(), 8)
        self.assertGreaterEqual(Skill.objects.count(), 20)
        self.assertGreaterEqual(Achievement.objects.count(), 3)

        # User explicit constraint: keep legacy Sitinjau Lauik, do not add the new ITS repo
        self.assertTrue(Project.objects.filter(slug='computer-vision-sitinjau-lauik').exists())
        self.assertFalse(Project.objects.filter(github_link__icontains='Intelligent-Transportation-System-Sitinjau-Lawuik').exists())

        # Verify 6 new flagship repos and 2 verified DOIs exist
        for slug in [
            'aeroguard-galodo',
            'aether-dc-greenops-ai',
            'telco-retention-decision-engine',
            'apexfin-ai',
            'pothole-classification-photometric-robustness',
            'yolov8s-p2-cbam-wiou-uav-micro-object-detection',
        ]:
            self.assertTrue(Project.objects.filter(slug=slug).exists(), f'Missing slug: {slug}')

        self.assertTrue(Publication.objects.filter(doi='10.35134/komtekinfo.v10i4.720').exists())
        self.assertTrue(Publication.objects.filter(doi='10.35134/komtekinfo.v11i3.721').exists())
