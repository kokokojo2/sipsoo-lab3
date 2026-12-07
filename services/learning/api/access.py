from api import clients
from api.models import SubscriptionCopy


def has_premium_access(user_id, authorization):
    copy = SubscriptionCopy.objects.filter(user_id=user_id).first()
    if copy is not None:
        return copy.premium_access
    subscription = clients.fetch_subscription(user_id, authorization)
    return bool(subscription and subscription["premium_access"])
