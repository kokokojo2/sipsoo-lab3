from rest_framework import serializers


class StartSessionSerializer(serializers.Serializer):
    topic_id = serializers.IntegerField()
    count = serializers.IntegerField(required=False, default=5, min_value=1, max_value=20)


class AnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    is_correct = serializers.BooleanField()


class CompleteSessionSerializer(serializers.Serializer):
    answers = AnswerSerializer(many=True, allow_empty=False)
