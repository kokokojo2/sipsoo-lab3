from django.urls import path

from api.views import LoginView

urlpatterns = [
    path("login", LoginView.as_view()),
]
