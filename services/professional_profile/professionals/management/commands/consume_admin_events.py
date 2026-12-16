from django.core.management.base import BaseCommand
from professionals.events.consumer import start_consumer


class Command(BaseCommand):
    help = "Consume moderation decisions from Administration"

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS(
                "Starting Profile RabbitMQ consumer..."
            )
        )
        start_consumer()