from django.core.management.base import BaseCommand

from portfolio.services.sync_service import sync_portfolio_data


class Command(BaseCommand):
    help = 'Idempotently synchronize Profile, Education, Skills, Experiences, Publications, Achievements, and GitHub Projects.'

    def handle(self, *args, **kwargs):
        summary = sync_portfolio_data()
        self.stdout.write(
            self.style.SUCCESS(
                f"Sync complete: {summary['projects']} projects, "
                f"{summary['publications']} publications, "
                f"{summary['experiences']} experiences, "
                f"{summary['skills']} skills, "
                f"{summary['achievements']} achievements."
            )
        )
