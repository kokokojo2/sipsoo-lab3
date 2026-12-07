from api import events, services


def handle_user_registered(event):
    subscription = services.ensure_subscription(event["user_id"])
    events.publish_subscription_changed(services.subscription_payload(subscription))
    return f"subscription ready for user {event['user_id']}"
