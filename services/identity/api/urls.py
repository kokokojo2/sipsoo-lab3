from django.urls import path

from api.views import LoginView, RegisterView

urlpatterns = [
    path("login", LoginView.as_view()),
    path("register", RegisterView.as_view()),
]
