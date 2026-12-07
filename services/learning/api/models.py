from django.db import models


class LearningSession(models.Model):
    ACTIVE = "active"
    COMPLETED = "completed"
    STATUSES = [(ACTIVE, "Active"), (COMPLETED, "Completed")]

    user_id = models.BigIntegerField(db_index=True)
    topic_id = models.BigIntegerField()
    question_ids = models.JSONField(default=list)
    status = models.CharField(max_length=20, choices=STATUSES, default=ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)


class AnswerLog(models.Model):
    session = models.ForeignKey(LearningSession, on_delete=models.CASCADE, related_name="answers")
    user_id = models.BigIntegerField(db_index=True)
    question_id = models.BigIntegerField(db_index=True)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
class SubscriptionCopy(models.Model):
    user_id = models.BigIntegerField(unique=True)
    plan = models.CharField(max_length=20)
    premium_access = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
