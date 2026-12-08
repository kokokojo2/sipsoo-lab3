from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from api.models import Explanation, RequestLog
from api.serializers import ExplanationRequestSerializer

FALLBACK_TEXT = "Перевірте відповідний розділ правил дорожнього руху."


def limit_reached(user_id):
    since = timezone.now() - timedelta(seconds=settings.AI_RATE_WINDOW_SECONDS)
    used = RequestLog.objects.filter(user_id=user_id, created_at__gte=since).count()
    return used >= settings.AI_RATE_LIMIT


class ExplanationView(APIView):
    def post(self, request):
        serializer = ExplanationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if limit_reached(request.user.id):
            return Response({"detail": "Rate limit exceeded"}, status=429)
        RequestLog.objects.create(user_id=request.user.id)

        question_id = serializer.validated_data["question_id"]
        explanation = Explanation.objects.filter(question_id=question_id).first()
        return Response(
            {
                "question_id": question_id,
                "explanation": explanation.text if explanation else FALLBACK_TEXT,
            }
        )
