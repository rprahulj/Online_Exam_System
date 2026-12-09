
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.attempts.models import ExamAttempt, StudentAnswer


@login_required
def attempt_list(request):
    if request.user.is_student():
        attempts = ExamAttempt.objects.filter(student=request.user).select_related("exam", "exam__subject")
    elif request.user.is_teacher():
        attempts = ExamAttempt.objects.filter(exam__created_by=request.user).select_related("student", "exam")
    else:
        attempts = ExamAttempt.objects.select_related("student", "exam")

    for item in attempts:
        item.check_and_expire_if_due()

    return render(request, "results/attempt_list.html", {"attempts": attempts})


@login_required
def attempt_detail(request, attempt_id):
    attempt = get_object_or_404(ExamAttempt, pk=attempt_id)
    if (
        attempt.student != request.user
        and attempt.exam.created_by != request.user
        and not request.user.is_admin_user()
    ):
        return redirect("accounts:dashboard_redirect")

    attempt.check_and_expire_if_due()
    answers = StudentAnswer.objects.filter(attempt=attempt).select_related("question", "selected_choice")
    return render(
        request,
        "results/attempt_result.html",
        {"attempt": attempt, "answers": answers},
    )