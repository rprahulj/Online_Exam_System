from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.permissions import IsStudent
from apps.questions.models import Choice, Question
from .models import ExamAttempt, StudentAnswer, create_exam_attempt
from .serializers import ExamAttemptSerializer, SaveAnswerSerializer


class StartAttemptAPIView(APIView):
    permission_classes = [IsStudent]

    def post(self, request, exam_id):
        from exams.models import Exam

        exam = get_object_or_404(Exam, pk=exam_id)
        try:
            attempt = create_exam_attempt(request.user, exam)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ExamAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class SaveAnswerAPIView(APIView):
    permission_classes = [IsStudent]

    def patch(self, request, attempt_id):
        attempt = get_object_or_404(ExamAttempt, pk=attempt_id, student=request.user)
        attempt.check_and_expire_if_due()
        if attempt.status != ExamAttempt.Status.IN_PROGRESS:
            return Response(
                {"detail": "Attempt is no longer in progress."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SaveAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        question = get_object_or_404(
            Question,
            pk=serializer.validated_data["question_id"],
            exam=attempt.exam,
        )
        choice_id = serializer.validated_data["choice_id"]
        choice = None
        if choice_id is not None:
            choice = get_object_or_404(Choice, pk=choice_id, question=question)

        StudentAnswer.objects.update_or_create(
            attempt=attempt,
            question=question,
            defaults={"selected_choice": choice},
        )
        return Response({"saved": True, "question_id": question.id, "choice_id": choice_id})


class SubmitAttemptAPIView(APIView):
    permission_classes = [IsStudent]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(ExamAttempt, pk=attempt_id, student=request.user)
        attempt.finalize_attempt(timed_out=False)
        return Response(ExamAttemptSerializer(attempt).data)