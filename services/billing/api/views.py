import pika
from django.db import transaction
from rest_framework.response import Response
from rest_framework.views import APIView

from api import events, services
from api.models import Subscription


class SubscriptionView(APIView):
    def get(self, request, user_id):
        subscription = Subscription.objects.filter(user_id=user_id).first()
        if subscription is None:
            return Response({"detail": "Subscription not found"}, status=404)
        return Response(services.subscription_payload(subscription))


class UpgradeView(APIView):
    def post(self, request, user_id):
        if request.user.id != user_id:
            return Response({"detail": "Cannot change another user's subscription"}, status=403)
        try:
            with transaction.atomic():
                subscription = services.ensure_subscription(user_id)
                if subscription.plan != Subscription.PREMIUM:
                    subscription.plan = Subscription.PREMIUM
                    subscription.save(update_fields=["plan"])
                    events.publish_subscription_changed(services.subscription_payload(subscription))
        except pika.exceptions.AMQPError as exc:
            return Response({"detail": "Event broker unavailable", "reason": str(exc)}, status=503)
        return Response(services.subscription_payload(subscription))
