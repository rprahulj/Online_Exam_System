from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.exams.models import Exam, Subject
from apps.attempts.models import ExamAttempt
from .forms import BootstrapLoginForm, StudentRegistrationForm
from .models import User


def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard_redirect")
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful.")
            return redirect("accounts:dashboard_redirect")
    else:
        form = StudentRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard_redirect")
    if request.method == "POST":
        form = BootstrapLoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("accounts:dashboard_redirect")
    else:
        form = BootstrapLoginForm()
    return render(request, "accounts/login.html", {"form": form})


@login_required
def dashboard_redirect(request):
    if request.user.is_admin_user():
        return redirect("accounts:admin_dashboard")
    if request.user.is_teacher():
        return redirect("exams:teacher_dashboard")
    return redirect("exams:student_dashboard")


@login_required
def admin_dashboard(request):
    if not request.user.is_admin_user():
        messages.error(request, "Admin access required.")
        return redirect("accounts:dashboard_redirect")

    if request.method == "POST":
        subject_name = request.POST.get("subject_name", "").strip()
        if subject_name:
            Subject.objects.get_or_create(name=subject_name)
            messages.success(request, "Subject saved.")
        return redirect("accounts:admin_dashboard")

    students = User.objects.filter(role=User.Role.STUDENT).order_by("username")
    teachers = User.objects.filter(role=User.Role.TEACHER).order_by("username")
    subjects = Subject.objects.order_by("name")
    exams = Exam.objects.select_related("subject", "created_by").order_by("-created_at")

    context = {
        "students": students,
        "teachers": teachers,
        "subjects": subjects,
        "exams": exams,
        "student_count": students.count(),
        "teacher_count": teachers.count(),
        "subject_count": subjects.count(),
        "exam_count": exams.count(),
    }
    return render(request, "accounts/admin_dashboard.html", context)


@login_required
@require_POST
def toggle_user_active(request, user_id):
    if not request.user.is_admin_user():
        messages.error(request, "Admin access required.")
        return redirect("accounts:dashboard_redirect")
    target_user = get_object_or_404(User, pk=user_id)
    if target_user.pk != request.user.pk:
        target_user.is_active = not target_user.is_active
        target_user.save(update_fields=["is_active"])
        messages.success(request, f"Updated status for {target_user.username}.")
    return redirect("accounts:admin_dashboard")


@login_required
@require_POST
def create_teacher(request):
    if not request.user.is_admin_user():
        messages.error(request, "Admin access required.")
        return redirect("accounts:dashboard_redirect")
    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "").strip()
    email = request.POST.get("email", "").strip()
    if username and password:
        if not User.objects.filter(username=username).exists():
            User.objects.create_user(
                username=username,
                email=email,
                password=password,
                role=User.Role.TEACHER,
            )
            messages.success(request, f"Teacher account '{username}' created.")
        else:
            messages.warning(request, "Username already exists.")
    return redirect("accounts:admin_dashboard")