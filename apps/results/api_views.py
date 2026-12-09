
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from apps.attempts.models import ExamAttempt
from apps.attempts.serializers import ExamAttemptSerializer


class StudentAttemptListAPIView(generics.ListAPIView):
    serializer_class = ExamAttemptSerializer

    def get_queryset(self):
        return ExamAttempt.objects.filter(student=self.request.user).select_related("exam")


class AttemptResultDetailAPIView(generics.RetrieveAPIView):
    serializer_class = ExamAttemptSerializer
    lookup_url_kwarg = "attempt_id"

    def get_object(self):
        attempt = get_object_or_404(ExamAttempt, pk=self.kwargs["attempt_id"])
        if attempt.student != self.request.user and attempt.exam.created_by != self.request.user:
            raise PermissionDenied("Not allowed to view this attempt.")
        attempt.check_and_expire_if_due()
        return attempt