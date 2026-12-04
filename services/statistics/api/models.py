from django.db import models


class UserStats(models.Model):
    user_id = models.BigIntegerField(unique=True)
    sessions_completed = models.PositiveIntegerField(default=0)
    total_answers = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)


class ProcessedSession(models.Model):
    session_id = models.BigIntegerField(unique=True)
