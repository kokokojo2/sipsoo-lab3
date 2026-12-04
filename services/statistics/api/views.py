from rest_framework.response import Response
from rest_framework.views import APIView

from api.models import UserStats


class UserStatsView(APIView):
    def get(self, request, user_id):
        stats = UserStats.objects.filter(user_id=user_id).first()
        total = stats.total_answers if stats else 0
        correct = stats.correct_answers if stats else 0
        return Response(
            {
                "user_id": user_id,
                "sessions_completed": stats.sessions_completed if stats else 0,
                "total_answers": total,
                "correct_answers": correct,
                "incorrect_answers": total - correct,
            }
        )
