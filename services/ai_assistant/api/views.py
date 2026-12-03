from rest_framework.response import Response
from rest_framework.views import APIView

from api.models import Explanation
from api.serializers import ExplanationRequestSerializer

FALLBACK_TEXT = "Перевірте відповідний розділ правил дорожнього руху."


class ExplanationView(APIView):
    def post(self, request):
        serializer = ExplanationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question_id = serializer.validated_data["question_id"]
        explanation = Explanation.objects.filter(question_id=question_id).first()
        return Response(
            {
                "question_id": question_id,
                "explanation": explanation.text if explanation else FALLBACK_TEXT,
            }
        )
