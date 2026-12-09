from rest_framework import serializers
from .models import Exam


class ExamSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    is_open_now = serializers.BooleanField(read_only=True)

    class Meta:
        model = Exam
        fields = [
            "id",
            "title",
            "subject",
            "subject_name",
            "description",
            "duration_minutes",
            "start_time",
            "end_time",
            "max_attempts",
            "is_published",
            "is_open_now",
        ]