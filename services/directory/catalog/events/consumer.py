
import json
import logging
import uuid

import pika

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from catalog.models import ProfessionalDirectory, ProcessedEvent


logger = logging.getLogger(__name__)

EVENT_TYPES = [
    "ProfessionalCreated",
    "ProfessionalUpdated",
    "ProfessionalStatusChanged",
]


def process_event(event):
    # Verify the event envelope
    event_id = uuid.UUID(str(event["event_id"]))
    event_type = event["event_type"]
    data = event["data"]

    if event_type not in EVENT_TYPES:
        raise ValueError(f"Unknown event type: {event_type}")

    professional_id = uuid.UUID(str(data["id"]))

    with transaction.atomic():

        # Avoid processing the same event twice
        if ProcessedEvent.objects.filter(event_id=event_id).exists():
            logger.info("Duplicate event ignored: %s", event_id)
            return

        if event_type == "ProfessionalStatusChanged":

            professional = ProfessionalDirectory.objects.select_for_update().get(
                id=professional_id
            )

            if "status" in data:
                professional.status = data["status"]

            if "is_active" in data:
                professional.is_active = data["is_active"]

            professional.save()

        else:
            updated_at = timezone.now()

            if data.get("updated_at"):
                parsed_date = parse_datetime(data["updated_at"])
                if parsed_date:
                    updated_at = parsed_date

            defaults = {
                "full_name": data["full_name"],
                "category_id": uuid.UUID(str(data["category_id"])),
                "city": data["city"],
                "budget_min": data["budget_min"],
                "budget_max": data["budget_max"],
                "experience_years": data["experience_years"],
                "phone": data["phone"],
                "description": data["description"],
                "availability": data["availability"],
                "status": data["status"],
                "is_active": data["is_active"],
                "updated_at": updated_at,
            }

            ProfessionalDirectory.objects.update_or_create(
                id=professional_id,
                defaults=defaults,
            )

        ProcessedEvent.objects.create(
            event_id=event_id,
            event_type=event_type,
        )


def callback(channel, method, properties, body):
    try:
        event = json.loads(body.decode("utf-8"))
        process_event(event)

        channel.basic_ack(delivery_tag=method.delivery_tag)

        logger.info(
            "Successfully processed event: %s",
            event.get("event_type")
        )

    except Exception:
        logger.exception("Error while processing RabbitMQ event")

        # Requeue the message so a temporary failure does not lose it.
        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True
        )


def start_consumer():
    credentials = pika.PlainCredentials(
        settings.RABBITMQ_USER,
        settings.RABBITMQ_PASSWORD,
    )

    parameters = pika.ConnectionParameters(
        host=settings.RABBITMQ_HOST,
        port=settings.RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300,
    )

    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()

    channel.exchange_declare(
        exchange=settings.RABBITMQ_EXCHANGE,
        exchange_type="topic",
        durable=True,
    )

    channel.queue_declare(
        queue=settings.RABBITMQ_QUEUE,
        durable=True,
    )

    for event_type in EVENT_TYPES:
        channel.queue_bind(
            exchange=settings.RABBITMQ_EXCHANGE,
            queue=settings.RABBITMQ_QUEUE,
            routing_key=event_type,
        )

    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(
        queue=settings.RABBITMQ_QUEUE,
        on_message_callback=callback,
    )

    print("Directory is waiting for Profile events...")

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        if connection.is_open:
            connection.close()
