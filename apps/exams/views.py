from django.contrib import messages
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from apps.attempts.models import ExamAttempt
from .forms import ExamForm
from .models import Exam


@login_required
def student_dashboard(request):
    if not request.user.is_student():
        return redirect("accounts:dashboard_redirect")

    now = timezone.now()
    available_exams = Exam.objects.filter(
        is_published=True,
        start_time__lte=now,
        end_time__gte=now,
    ).select_related("subject")

    attempts = ExamAttempt.objects.filter(student=request.user).select_related("exam", "exam__subject")

    context = {
        "available_exams": available_exams,
        "recent_attempts": attempts[:10],
        "available_count": available_exams.count(),
        "completed_count": attempts.exclude(status=ExamAttempt.Status.IN_PROGRESS).count(),
    }
    return render(request, "student/dashboard.html", context)


@login_required
def student_exam_list(request):
    if not request.user.is_student():
        return redirect("accounts:dashboard_redirect")

    now = timezone.now()
    exams = Exam.objects.filter(
        is_published=True,
        start_time__lte=now,
        end_time__gte=now,
    ).select_related("subject")

    attempt_counts = {
        row["exam_id"]: row["total"]
        for row in (
            ExamAttempt.objects.filter(student=request.user)
            .values("exam_id")
            .annotate(total=Count("id"))
        )
    }

    exam_rows = []
    for exam in exams:
        used = attempt_counts.get(exam.id, 0)
        exam_rows.append({
            "exam": exam,
            "attempts_used": used,
            "can_start": used < exam.max_attempts,
        })

    return render(request, "student/exam_list.html", {"exam_rows": exam_rows})


@login_required
def teacher_dashboard(request):
    if not request.user.is_teacher() and not request.user.is_admin_user():
        return redirect("accounts:dashboard_redirect")

    exams = Exam.objects.filter(created_by=request.user).select_related("subject").prefetch_related("questions")
    total_attempts = ExamAttempt.objects.filter(exam__created_by=request.user).count()

    context = {
        "exams": exams,
        "exam_count": exams.count(),
        "published_count": exams.filter(is_published=True).count(),
        "total_attempts": total_attempts,
    }
    return render(request, "teacher/dashboard.html", context)


@login_required
def exam_create(request):
    if not request.user.is_teacher() and not request.user.is_admin_user():
        return redirect("accounts:dashboard_redirect")

    if request.method == "POST":
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.created_by = request.user
            exam.save()
            messages.success(request, "Exam created.")
            return redirect("exams:teacher_dashboard")
    else:
        form = ExamForm()
    return render(request, "exams/exam_form.html", {"form": form, "heading": "Create Exam"})


@login_required
def exam_edit(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id, created_by=request.user)
    if request.method == "POST":
        form = ExamForm(request.POST, instance=exam)
        if form.is_valid():
            form.save()
            messages.success(request, "Exam updated.")
            return redirect("exams:teacher_dashboard")
    else:
        form = ExamForm(instance=exam)
    return render(request, "exams/exam_form.html", {"form": form, "heading": "Edit Exam", "exam": exam})


@login_required
@require_POST
def exam_toggle_publish(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id, created_by=request.user)
    exam.is_published = not exam.is_published
    exam.save(update_fields=["is_published"])
    state = "published" if exam.is_published else "unpublished"
    messages.success(request, f"Exam {state}.")
    return redirect("exams:teacher_dashboard")


@login_required
def teacher_exam_attempts(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id, created_by=request.user)
    attempts = ExamAttempt.objects.filter(exam=exam).select_related("student").order_by("-started_at")
    return render(request, "teacher/exam_attempts.html", {"exam": exam, "attempts": attempts})