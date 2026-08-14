from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Demo seeding is disabled. WorkHub starts empty so you can enter real work."

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("seed_demo is disabled. The app is meant to stay empty of dummy data."))
