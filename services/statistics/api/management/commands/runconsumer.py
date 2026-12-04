import json
import time

import pika
from django.conf import settings
from django.core.management.base import BaseCommand

from api.services import apply_session_completed

ROUTING_KEY = "session.completed"


class Command(BaseCommand):
    help = "Consume session.completed events and update user statistics"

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
        channel.exchange_declare(exchange=settings.EVENTS_EXCHANGE, exchange_type="topic", durable=True)
        channel.queue_declare(queue=settings.STATISTICS_QUEUE, durable=True)
        channel.queue_bind(
            queue=settings.STATISTICS_QUEUE,
            exchange=settings.EVENTS_EXCHANGE,
            routing_key=ROUTING_KEY,
        )
        channel.basic_qos(prefetch_count=10)
        channel.basic_consume(queue=settings.STATISTICS_QUEUE, on_message_callback=self.on_message)
        self.stdout.write("consumer started")
        channel.start_consuming()

    def on_message(self, channel, method, properties, body):
        event = json.loads(body)
        applied = apply_session_completed(event)
        outcome = "applied" if applied else "duplicate"
        self.stdout.write(f"session {event['session_id']} {outcome}")
        channel.basic_ack(delivery_tag=method.delivery_tag)
