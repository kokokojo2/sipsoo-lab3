from rest_framework.response import Response
from rest_framework.views import APIView

from api.models import Subscription


class SubscriptionView(APIView):
    def get(self, request, user_id):
        subscription = Subscription.objects.filter(user_id=user_id).first()
        plan = subscription.plan if subscription else Subscription.FREE
        return Response(
            {
                "user_id": user_id,
                "plan": plan,
                "premium_access": plan == Subscription.PREMIUM,
            }
        )
