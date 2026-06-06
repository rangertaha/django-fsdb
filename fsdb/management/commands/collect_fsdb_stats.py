"""Recompute and store cached file counts for systems, applications and categories."""

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Recompute cached file counts for systems, applications and categories."

    def handle(self, *args, **options):
        pass
