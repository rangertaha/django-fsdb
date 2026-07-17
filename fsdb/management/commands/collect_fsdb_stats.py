"""Recompute and store cached file counts for systems, applications and categories."""

from django.core.management.base import BaseCommand

from fsdb.models import Application, Category, System


class Command(BaseCommand):
    help = "Recompute cached file counts for systems, applications and categories."

    def handle(self, *args, **options):
        updated = 0
        for model in (System, Application, Category):
            for obj in model.objects.all():
                obj.update_count()
                updated += 1
        self.stdout.write(self.style.SUCCESS(f"Updated cached counts for {updated} record(s)."))
