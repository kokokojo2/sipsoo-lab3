from api import clients
from api.models import SubscriptionCopy


def load_plan(user_id, authorization):
    copy = SubscriptionCopy.objects.filter(user_id=user_id).first()
    if copy is not None:
        return {"plan": copy.plan, "premium_access": copy.premium_access}
    subscription = clients.fetch_subscription(user_id, authorization)
    if subscription is None:
        return {"plan": "free", "premium_access": False}
    return {"plan": subscription["plan"], "premium_access": subscription["premium_access"]}


def has_premium_access(user_id, authorization):
    return load_plan(user_id, authorization)["premium_access"]
