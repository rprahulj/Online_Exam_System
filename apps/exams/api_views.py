from django.utils import timezone
from rest_framework import generics
from apps.accounts.permissions import IsStudent
from .models import Exam
from .serializers import ExamSerializer


class AvailableExamListAPIView(generics.ListAPIView):
    serializer_class = ExamSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        now = timezone.now()
        return Exam.objects.filter(
            is_published=True,
            start_time__lte=now,
            end_time__gte=now,
        ).select_related("subject")