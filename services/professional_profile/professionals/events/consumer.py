


import json
import logging
import uuid

import pika

from django.conf import settings
from django.db import transaction

from professionals.models import Professional, ProcessedEvent
from professionals.events.publisher import publish_event

logger = logging.getLogger(__name__)

EVENT_TYPES = [
    "ProfessionalModerationDecided",
    "ProfessionalActivationChanged",
]

QUEUE_NAME = "profile_moderation_queue"


def process_event(event):
    event_id = uuid.UUID(str(event["event_id"]))
    event_type = event["event_type"]
    data = event["data"]

    if event_type not in EVENT_TYPES:
        raise ValueError(f"Unknown event type: {event_type}")

    professional_id = uuid.UUID(str(data["id"]))

    with transaction.atomic():
        if ProcessedEvent.objects.filter(event_id=event_id).exists():
            logger.info("Duplicate event ignored: %s", event_id)
            return None

        professional = Professional.objects.select_for_update().get(
            id=professional_id
        )

        if event_type == "ProfessionalModerationDecided":
            new_status = data["status"]

            if new_status not in (
                Professional.Status.APPROVED,
                Professional.Status.REJECTED,
            ):
                raise ValueError(
                    f"Invalid moderation status: {new_status}"
                )

            professional.status = new_status
            professional.is_active = data.get(
                "is_active",
                new_status == Professional.Status.APPROVED,
            )

            professional.rejection_reason = (
                data.get("reason", "")
                if new_status == Professional.Status.REJECTED
                else ""
            )

            update_fields = [
                "status",
                "is_active",
                "rejection_reason",
                "updated_at",
            ]

        else:
            # Activation / deactivation manuelle
            if professional.status != Professional.Status.APPROVED:
                raise ValueError(
                    "Only approved professionals can be activated or deactivated."
                )

            if "is_active" not in data or not isinstance(
                data["is_active"], bool
            ):
                raise ValueError("is_active must be a boolean.")

            professional.is_active = data["is_active"]

            update_fields = ["is_active", "updated_at"]

        professional.save(update_fields=update_fields)

        ProcessedEvent.objects.create(
            event_id=event_id,
            event_type=event_type,
        )

        logger.info(
            "Professional %s updated: status=%s, is_active=%s",
            professional_id,
            professional.status,
            professional.is_active,
        )

    return {
        "id": str(professional.id),
        "status": professional.status,
        "is_active": professional.is_active,
        "rejection_reason": professional.rejection_reason,
    }


def callback(channel, method, properties, body):
    try:
        event = json.loads(body.decode("utf-8"))
        result = process_event(event)

        if result is not None:
            publish_event("ProfessionalStatusChanged", result)

        channel.basic_ack(delivery_tag=method.delivery_tag)

    except Exception:
        logger.exception("Error processing Profile event")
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

    try:
        channel = connection.channel()

        channel.exchange_declare(
            exchange=settings.RABBITMQ_EXCHANGE,
            exchange_type="topic",
            durable=True,
        )

        channel.queue_declare(
            queue=QUEUE_NAME,
            durable=True,
        )

        for event_type in EVENT_TYPES:
            channel.queue_bind(
                exchange=settings.RABBITMQ_EXCHANGE,
                queue=QUEUE_NAME,
                routing_key=event_type,
            )

        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(
            queue=QUEUE_NAME,
            on_message_callback=callback,
        )

        print("Profile is waiting for Administration decisions...")

        channel.start_consuming()

    except KeyboardInterrupt:
        channel.stop_consuming()

    finally:
        if connection.is_open:
            connection.close()

