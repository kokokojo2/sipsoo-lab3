from django.db import models


class Subscription(models.Model):
    FREE = "free"
    PREMIUM = "premium"
    PLANS = [(FREE, "Free"), (PREMIUM, "Premium")]

    user_id = models.BigIntegerField(unique=True)
    plan = models.CharField(max_length=20, choices=PLANS, default=FREE)

    def __str__(self):
        return f"{self.user_id}: {self.plan}"
