from django.core.management.base import BaseCommand
from matches.models import Match


class Command(BaseCommand):
    help = "Create the always-live demo match"

    def handle(self, *args, **opts):
        m, created = Match.objects.get_or_create(
            id="demo",
            defaults={"team_a": "India", "team_b": "Australia", "max_overs": 5},
        )
        self.stdout.write("created demo" if created else "demo exists")