from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.db import models, transaction
from django.utils import timezone
from apps.exams.models import Exam
from apps.questions.models import Choice, Question


class ExamAttempt(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        SUBMITTED = "SUBMITTED", "Submitted"
        TIMED_OUT = "TIMED_OUT", "Timed Out"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exam_attempts",
    )
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="attempts")
    started_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    submitted_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IN_PROGRESS,
    )
    score = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        ordering = ["-started_at"]
        indexes = [
            models.Index(fields=["student", "exam"]),
        ]

    def __str__(self):
        return f"{self.student.username} - {self.exam.title} ({self.status})"

    @property
    def remaining_seconds(self):
        if self.status != self.Status.IN_PROGRESS:
            return 0
        delta = (self.expires_at - timezone.now()).total_seconds()
        return max(0, int(delta))

    def check_and_expire_if_due(self):
        """Lazily closes an in-progress attempt when server time passes expires_at."""
        if self.status == self.Status.IN_PROGRESS and timezone.now() >= self.expires_at:
            self.finalize_attempt(timed_out=True)

    def finalize_attempt(self, timed_out=False):
        with transaction.atomic():
            attempt = ExamAttempt.objects.select_for_update().get(pk=self.pk)
            if attempt.status != self.Status.IN_PROGRESS:
                self.status = attempt.status
                self.score = attempt.score
                self.submitted_at = attempt.submitted_at
                return

            now = timezone.now()
            total = Decimal("0.00")

            questions = Question.objects.filter(exam=attempt.exam).prefetch_related("choices")
            answers_by_q = {
                ans.question_id: ans
                for ans in StudentAnswer.objects.filter(attempt=attempt).select_related("selected_choice")
            }

            for q in questions:
                ans = answers_by_q.get(q.id)
                if ans and ans.selected_choice_id:
                    if ans.selected_choice.is_correct:
                        awarded = q.marks
                    else:
                        awarded = -abs(q.negative_marks)
                    ans.marks_awarded = awarded
                    ans.save(update_fields=["marks_awarded"])
                    total += awarded

            attempt.score = total
            attempt.submitted_at = now
            attempt.status = self.Status.TIMED_OUT if timed_out else self.Status.SUBMITTED
            attempt.save(update_fields=["score", "submitted_at", "status"])

            self.status = attempt.status
            self.score = attempt.score
            self.submitted_at = attempt.submitted_at


class StudentAnswer(models.Model):
    attempt = models.ForeignKey(ExamAttempt, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(
        Choice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    marks_awarded = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("0.00"))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("attempt", "question")

    def __str__(self):
        return f"Attempt {self.attempt_id} - Q{self.question_id}"


def create_exam_attempt(student, exam):
    """Creates a new attempt safely under row lock, enforcing max_attempts."""
    with transaction.atomic():
        locked_exam = Exam.objects.select_for_update().get(pk=exam.pk)
        now = timezone.now()
        if not (locked_exam.is_published and locked_exam.start_time <= now <= locked_exam.end_time):
            raise ValueError("Exam is not currently open.")

        existing_count = ExamAttempt.objects.filter(student=student, exam=locked_exam).count()
        if existing_count >= locked_exam.max_attempts:
            raise ValueError("Maximum attempts reached for this exam.")

        expires_at = now + timedelta(minutes=locked_exam.duration_minutes)
        return ExamAttempt.objects.create(
            student=student,
            exam=locked_exam,
            expires_at=expires_at,
        )