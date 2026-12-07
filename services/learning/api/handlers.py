from api.models import SubscriptionCopy


def handle_subscription_changed(event):
    SubscriptionCopy.objects.update_or_create(
        user_id=event["user_id"],
        defaults={"plan": event["plan"], "premium_access": event["premium_access"]},
    )
    return f"plan of user {event['user_id']} is {event['plan']}"
