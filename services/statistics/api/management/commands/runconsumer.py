import json
import logging
import time

import pika
from django.conf import settings
from django.core.management.base import BaseCommand

from api import handlers, request_id

logger = logging.getLogger("consumer")


def bindings():
    return [
        (settings.STATISTICS_QUEUE, settings.EVENTS_EXCHANGE, "session.completed", handlers.handle_session_completed),
        (settings.USER_REGISTERED_QUEUE, settings.IDENTITY_EXCHANGE, "user.registered", handlers.handle_user_registered),
    ]


class Command(BaseCommand):
    help = "Consume learning and identity events and update user statistics"

    def handle(self, *args, **options):
        while True:
            try:
                self.consume()
            except pika.exceptions.AMQPError as exc:
                self.stderr.write(f"broker connection lost: {exc}")
                time.sleep(3)

    def consume(self):
        connection = pika.BlockingConnection(pika.URLParameters(settings.RABBITMQ_URL))
        channel = connection.channel()
        channel.basic_qos(prefetch_count=10)
        for queue, exchange, routing_key, handler in bindings():
            channel.exchange_declare(exchange=exchange, exchange_type="topic", durable=True)
            channel.queue_declare(queue=queue, durable=True)
            channel.queue_bind(queue=queue, exchange=exchange, routing_key=routing_key)
            channel.basic_consume(queue=queue, on_message_callback=self.callback(handler))
        self.stdout.write("consumer started")
        channel.start_consuming()

    def callback(self, handler):
        def on_message(channel, method, properties, body):
            headers = properties.headers or {}
            token = request_id.current.set(headers.get("request_id", "-"))
            try:
                outcome = handler(json.loads(body))
                logger.info("%s: %s", method.routing_key, outcome)
            finally:
                request_id.current.reset(token)
            channel.basic_ack(delivery_tag=method.delivery_tag)

        return on_message
