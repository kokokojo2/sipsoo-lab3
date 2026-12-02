from django.urls import path

from api.views import QuestionListView, TopicListView

urlpatterns = [
    path("topics", TopicListView.as_view()),
    path("questions", QuestionListView.as_view()),
]
