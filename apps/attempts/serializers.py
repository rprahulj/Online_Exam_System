from rest_framework import serializers
from .models import ExamAttempt, StudentAnswer


class SaveAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    choice_id = serializers.IntegerField(allow_null=True)


class ExamAttemptSerializer(serializers.ModelSerializer):
    remaining_seconds = serializers.IntegerField(read_only=True)

    class Meta:
        model = ExamAttempt
        fields = [
            "id",
            "exam",
            "started_at",
            "expires_at",
            "submitted_at",
            "status",
            "score",
            "remaining_seconds",
        ]