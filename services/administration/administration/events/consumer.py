
import json
import logging
import uuid

import pika

from django.conf import settings
from django.db import transaction

from administration.models import ModerationRequest


logger = logging.getLogger(__name__)

EVENT_TYPES = ["ProfessionalCreated"]


def process_event(event):
    # Validate event envelope
    event_id = uuid.UUID(str(event["event_id"]))
    event_type = event["event_type"]
    data = event["data"]

    if event_type not in EVENT_TYPES:
        raise ValueError(f"Unknown event type: {event_type}")

    professional_id = uuid.UUID(str(data["id"]))

    with transaction.atomic():
        moderation_request, created = (
            ModerationRequest.objects.get_or_create(
                professional_id=professional_id,
                defaults={
                    "status": ModerationRequest.Status.PENDING
                },
            )
        )

        if created:
            logger.info(
                "Created moderation request for professional %s "
                "(event %s)",
                professional_id,
                event_id,
            )
        else:
            logger.info(
                "Moderation request already exists for professional %s",
                professional_id,
            )

    return moderation_request, created


def callback(channel, method, properties, body):
    try:
        event = json.loads(body.decode("utf-8"))

        process_event(event)

        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )

    except Exception:
        logger.exception(
            "Error while processing ProfessionalCreated event"
        )

        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True,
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

    print("Administration is waiting for Profile events...")

    try:
        channel.start_consuming()

    except KeyboardInterrupt:
        channel.stop_consuming()

    finally:
        if connection.is_open:
            connection.close()
