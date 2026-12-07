from api.models import Subscription


def subscription_payload(subscription):
    return {
        "user_id": subscription.user_id,
        "plan": subscription.plan,
        "premium_access": subscription.plan == Subscription.PREMIUM,
    }


def ensure_subscription(user_id):
    subscription, _ = Subscription.objects.get_or_create(user_id=user_id)
    return subscription
