from rest_framework import serializers
from .models import Choice, Question


class StudentChoiceSerializer(serializers.ModelSerializer):
    """Excludes is_correct so answers cannot be inspected in API responses."""

    class Meta:
        model = Choice
        fields = ["id", "text"]


class StudentQuestionSerializer(serializers.ModelSerializer):
    choices = StudentChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "order", "text", "marks", "negative_marks", "choices"]