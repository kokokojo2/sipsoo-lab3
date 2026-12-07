from django.urls import path

from api.views import SubscriptionView, UpgradeView

urlpatterns = [
    path("subscriptions/<int:user_id>", SubscriptionView.as_view()),
    path("subscriptions/<int:user_id>/upgrade", UpgradeView.as_view()),
]
