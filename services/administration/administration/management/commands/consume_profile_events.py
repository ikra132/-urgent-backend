
from django.core.management.base import BaseCommand

from administration.events.consumer import start_consumer


class Command(BaseCommand):
    help = "Consume professional profile events from RabbitMQ"

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS(
                "Starting Administration RabbitMQ consumer..."
            )
        )

        start_consumer()
