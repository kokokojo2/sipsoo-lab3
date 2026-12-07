from api.models import UserStats
from api.services import apply_session_completed


def handle_session_completed(event):
    return "applied" if apply_session_completed(event) else "duplicate"


def handle_user_registered(event):
    _, created = UserStats.objects.get_or_create(user_id=event["user_id"])
    return "counters created" if created else "counters exist"
