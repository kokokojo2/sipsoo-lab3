from django.db import IntegrityError, transaction
from django.db.models import F

from api.models import ProcessedSession, UserStats


def apply_session_completed(event):
    try:
        with transaction.atomic():
            ProcessedSession.objects.create(session_id=event["session_id"])
            stats, _ = UserStats.objects.get_or_create(user_id=event["user_id"])
            UserStats.objects.filter(pk=stats.pk).update(
                sessions_completed=F("sessions_completed") + 1,
                total_answers=F("total_answers") + event["total"],
                correct_answers=F("correct_answers") + event["correct"],
            )
    except IntegrityError:
        return False
    return True
