from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.exams.models import Exam
from apps.questions.models import Choice, Question
from .models import ExamAttempt, StudentAnswer, create_exam_attempt


@login_required
@require_POST
def start_attempt(request, exam_id):
    if not request.user.is_student():
        return redirect("accounts:dashboard_redirect")

    exam = get_object_or_404(Exam, pk=exam_id)
    active = ExamAttempt.objects.filter(
        student=request.user,
        exam=exam,
        status=ExamAttempt.Status.IN_PROGRESS,
    ).first()

    if active:
        active.check_and_expire_if_due()
        if active.status == ExamAttempt.Status.IN_PROGRESS:
            return redirect("attempts:take_exam", attempt_id=active.id)

    try:
        attempt = create_exam_attempt(request.user, exam)
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("exams:student_exam_list")

    return redirect("attempts:take_exam", attempt_id=attempt.id)


@login_required
def take_exam(request, attempt_id):
    attempt = get_object_or_404(ExamAttempt, pk=attempt_id, student=request.user)
    attempt.check_and_expire_if_due()

    if attempt.status != ExamAttempt.Status.IN_PROGRESS:
        return redirect("results:attempt_detail", attempt_id=attempt.id)

    questions = list(attempt.exam.questions.prefetch_related("choices"))
    saved_map = {
        ans.question_id: ans.selected_choice_id
        for ans in StudentAnswer.objects.filter(attempt=attempt)
    }

    for q in questions:
        q.selected_choice_id = saved_map.get(q.id)

    return render(
        request,
        "exams/take_exam.html",
        {
            "attempt": attempt,
            "exam": attempt.exam,
            "questions": questions,
            "remaining_seconds": attempt.remaining_seconds,
        },
    )


@login_required
@require_POST
def submit_attempt(request, attempt_id):
    attempt = get_object_or_404(ExamAttempt, pk=attempt_id, student=request.user)
    if attempt.status == ExamAttempt.Status.IN_PROGRESS:
        questions = attempt.exam.questions.all()
        for q in questions:
            raw_choice = request.POST.get(f"question_{q.id}")
            choice = Choice.objects.filter(pk=raw_choice, question=q).first() if raw_choice else None
            StudentAnswer.objects.update_or_create(
                attempt=attempt,
                question=q,
                defaults={"selected_choice": choice},
            )
        attempt.finalize_attempt(timed_out=False)
        messages.success(request, "Exam submitted.")

    return redirect("results:attempt_detail", attempt_id=attempt.id)