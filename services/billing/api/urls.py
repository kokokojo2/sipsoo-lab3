from django.urls import path

from api.views import SubscriptionView

urlpatterns = [
    path("subscriptions/<int:user_id>", SubscriptionView.as_view()),
]
