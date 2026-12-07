from rest_framework.response import Response
from rest_framework.views import APIView

from api import services
from api.models import Subscription


class SubscriptionView(APIView):
    def get(self, request, user_id):
        subscription = Subscription.objects.filter(user_id=user_id).first()
        if subscription is None:
            return Response({"detail": "Subscription not found"}, status=404)
        return Response(services.subscription_payload(subscription))
