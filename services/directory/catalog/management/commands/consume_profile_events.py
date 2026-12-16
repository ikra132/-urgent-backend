
from django.core.management.base import BaseCommand

from catalog.events.consumer import start_consumer


class Command(BaseCommand):
    help = "Consume Professional Profile events from RabbitMQ"

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS("Starting Directory consumer...")
        )
        start_consumer()
