from django.urls import path

from api.views import UserStatsView

urlpatterns = [
    path("stats/<int:user_id>", UserStatsView.as_view()),
]
