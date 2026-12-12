
import json
import logging
import uuid

import pika

from django.conf import settings
from django.utils import timezone


logger = logging.getLogger(__name__)


def publish_event(event_type, data):
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": event_type,
        "occurred_at": timezone.now().isoformat(),
        "source": "profile",
        "data": dict(data),
    }

    credentials = pika.PlainCredentials(
        settings.RABBITMQ_USER,
        settings.RABBITMQ_PASSWORD,
    )

    parameters = pika.ConnectionParameters(
        host=settings.RABBITMQ_HOST,
        port=settings.RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=30,
    )

    connection = None

    try:
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()

        channel.exchange_declare(
            exchange=settings.RABBITMQ_EXCHANGE,
            exchange_type="topic",
            durable=True,
        )

        channel.basic_publish(
            exchange=settings.RABBITMQ_EXCHANGE,
            routing_key=event_type,
            body=json.dumps(event).encode("utf-8"),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                message_id=event["event_id"],
                timestamp=int(timezone.now().timestamp()),
            ),
        )

        logger.info("Published event: %s", event_type)

    except Exception:
        logger.exception("Failed to publish event: %s", event_type)
        raise

    finally:
        if connection and connection.is_open:
            connection.close()
