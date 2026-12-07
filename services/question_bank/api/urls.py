from django.urls import path

from api.views import ExplanationListView, QuestionListView, TopicListView

urlpatterns = [
    path("topics", TopicListView.as_view()),
    path("questions", QuestionListView.as_view()),
    path("questions/explanations", ExplanationListView.as_view()),
]
