from django.urls import path

from api.views import ExplanationView

urlpatterns = [
    path("explanations", ExplanationView.as_view()),
]
