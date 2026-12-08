from django.db import models


class Explanation(models.Model):
    question_id = models.BigIntegerField(unique=True)
    text = models.TextField()

    def __str__(self):
        return str(self.question_id)
class RequestLog(models.Model):
    user_id = models.BigIntegerField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
