from collections import defaultdict

import pika
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from api import access, clients, domain, events
from api.models import AnswerLog, LearningSession
from api.serializers import CompleteSessionSerializer, StartSessionSerializer


def load_categories(user_id, question_ids):
    history = defaultdict(list)
    logs = AnswerLog.objects.filter(user_id=user_id, question_id__in=question_ids).order_by("id")
    for log in logs:
        history[log.question_id].append(log.is_correct)
    return {question_id: domain.categorize(history[question_id]) for question_id in question_ids}


class StartSessionView(APIView):
    def post(self, request):
        serializer = StartSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        topic_id = serializer.validated_data["topic_id"]
        count = serializer.validated_data["count"]
        user_id = request.user.id
        authorization = request.headers["Authorization"]

        try:
            if not access.has_premium_access(user_id, authorization):
                return Response({"detail": "Premium subscription required"}, status=403)
            topic_questions = clients.fetch_topic_questions(topic_id, authorization)
        except clients.UpstreamError as exc:
            return Response({"detail": "Upstream service unavailable", "reason": str(exc)}, status=503)

        if not topic_questions:
            return Response({"detail": "Topic has no questions"}, status=404)

        by_id = {question["id"]: question for question in topic_questions}
        categories = load_categories(user_id, list(by_id))
        chosen_ids = domain.pick_questions(categories, count)

        session = LearningSession.objects.create(
            user_id=user_id, topic_id=topic_id, question_ids=chosen_ids
        )
        return Response(
            {
                "session_id": session.id,
                "topic_id": topic_id,
                "questions": [
                    {**by_id[question_id], "category": categories[question_id]}
                    for question_id in chosen_ids
                ],
            },
            status=201,
        )


class CompleteSessionView(APIView):
    def post(self, request, session_id):
        serializer = CompleteSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        answers = serializer.validated_data["answers"]

        session = get_object_or_404(LearningSession, id=session_id, user_id=request.user.id)
        if session.status == LearningSession.COMPLETED:
            return Response({"detail": "Session already completed"}, status=409)
        if any(answer["question_id"] not in session.question_ids for answer in answers):
            return Response({"detail": "Answer for a question outside the session"}, status=400)

        total = len(answers)
        correct = sum(1 for answer in answers if answer["is_correct"])

        try:
            with transaction.atomic():
                AnswerLog.objects.bulk_create(
                    [
                        AnswerLog(
                            session=session,
                            user_id=session.user_id,
                            question_id=answer["question_id"],
                            is_correct=answer["is_correct"],
                        )
                        for answer in answers
                    ]
                )
                session.status = LearningSession.COMPLETED
                session.completed_at = timezone.now()
                session.save(update_fields=["status", "completed_at"])
                events.publish_session_completed(
                    {
                        "user_id": session.user_id,
                        "session_id": session.id,
                        "topic_id": session.topic_id,
                        "total": total,
                        "correct": correct,
                    }
                )
        except pika.exceptions.AMQPError as exc:
            return Response({"detail": "Event broker unavailable", "reason": str(exc)}, status=503)

        return Response({"session_id": session.id, "total": total, "correct": correct})
class SessionExplanationsView(APIView):
    def get(self, request, session_id):
        session = get_object_or_404(LearningSession, id=session_id, user_id=request.user.id)
        if session.status != LearningSession.COMPLETED:
            return Response({"detail": "Session is not completed"}, status=409)

        authorization = request.headers["Authorization"]
        wrong_ids = list(
            session.answers.filter(is_correct=False).values_list("question_id", flat=True)
        )

        found = {}
        ai_available = True
        for question_id in wrong_ids:
            if not ai_available:
                break
            try:
                found[question_id] = {
                    "text": clients.fetch_ai_explanation(question_id, authorization),
                    "source": "ai",
                }
            except clients.UpstreamError:
                ai_available = False

        missing = [question_id for question_id in wrong_ids if question_id not in found]
        if missing:
            try:
                static = clients.fetch_static_explanations(missing, authorization)
            except clients.UpstreamError as exc:
                return Response({"detail": "Upstream service unavailable", "reason": str(exc)}, status=503)
            for question_id in missing:
                found[question_id] = {"text": static.get(question_id, ""), "source": "static"}

        return Response(
            {
                "session_id": session.id,
                "degraded": bool(missing),
                "explanations": [{"question_id": qid, **found[qid]} for qid in wrong_ids],
            }
        )
def collect_optional(fetch, *args):
    try:
        return fetch(*args), True
    except clients.UpstreamError:
        return None, False


class DashboardView(APIView):
    def get(self, request):
        user_id = request.user.id
        authorization = request.headers["Authorization"]

        statistics, statistics_ok = collect_optional(clients.fetch_statistics, user_id, authorization)
        subscription, subscription_ok = collect_optional(access.load_plan, user_id, authorization)
        topics, topics_ok = collect_optional(clients.fetch_topics, authorization)

        sessions = LearningSession.objects.filter(user_id=user_id)
        return Response(
            {
                "user_id": user_id,
                "statistics": statistics,
                "subscription": subscription,
                "topics": topics,
                "recent_sessions": [
                    {"session_id": s.id, "topic_id": s.topic_id, "status": s.status}
                    for s in sessions.order_by("-id")[:5]
                ],
                "unavailable": [
                    name
                    for name, ok in (
                        ("statistics", statistics_ok),
                        ("subscription", subscription_ok),
                        ("topics", topics_ok),
                    )
                    if not ok
                ],
            }
        )
