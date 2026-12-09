import json

import pika
from django.conf import settings

from api import request_id

SESSION_COMPLETED = "session.completed"


def publish_session_completed(payload):
    connection = pika.BlockingConnection(pika.URLParameters(settings.RABBITMQ_URL))
    try:
        channel = connection.channel()
        channel.exchange_declare(exchange=settings.EVENTS_EXCHANGE, exchange_type="topic", durable=True)
        channel.basic_publish(
            exchange=settings.EVENTS_EXCHANGE,
            routing_key=SESSION_COMPLETED,
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=2,
                headers={"request_id": request_id.current.get()},
            ),
        )
    finally:
        connection.close()
