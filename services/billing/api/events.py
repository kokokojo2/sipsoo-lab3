import json

import pika
from django.conf import settings

from api import request_id


def publish(routing_key, payload):
    connection = pika.BlockingConnection(pika.URLParameters(settings.RABBITMQ_URL))
    try:
        channel = connection.channel()
        channel.exchange_declare(exchange=settings.EVENTS_EXCHANGE, exchange_type="topic", durable=True)
        channel.basic_publish(
            exchange=settings.EVENTS_EXCHANGE,
            routing_key=routing_key,
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=2,
                headers={"request_id": request_id.current.get()},
            ),
        )
    finally:
        connection.close()


def publish_subscription_changed(payload):
    publish("subscription.changed", payload)
