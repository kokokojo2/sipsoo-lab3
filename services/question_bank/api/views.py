from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from api.models import Question, Topic
from api.serializers import QuestionSerializer, TopicSerializer


class TopicListView(ListAPIView):
    queryset = Topic.objects.all()
    serializer_class = TopicSerializer
    pagination_class = None


class QuestionListView(APIView):
    def get(self, request):
        queryset = Question.objects.prefetch_related("answers")

        topic_id = request.query_params.get("topic_id")
        if topic_id:
            queryset = queryset.filter(topic_id=topic_id)

        ids = request.query_params.get("ids")
        if ids:
            queryset = queryset.filter(id__in=[int(i) for i in ids.split(",") if i])

        if request.query_params.get("random"):
            queryset = queryset.order_by("?")

        count = request.query_params.get("count")
        if count:
            queryset = queryset[: int(count)]

        return Response(QuestionSerializer(queryset, many=True).data)
class ExplanationListView(APIView):
    def get(self, request):
        ids = [int(i) for i in request.query_params.get("ids", "").split(",") if i]
        questions = Question.objects.filter(id__in=ids)
        return Response([{"question_id": q.id, "explanation": q.explanation} for q in questions])
