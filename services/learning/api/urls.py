from django.urls import path

from api.views import CompleteSessionView, DashboardView, SessionExplanationsView, StartSessionView

urlpatterns = [
    path("dashboard", DashboardView.as_view()),
    path("sessions/start", StartSessionView.as_view()),
    path("sessions/<int:session_id>/complete", CompleteSessionView.as_view()),
    path("sessions/<int:session_id>/explanations", SessionExplanationsView.as_view()),
]
