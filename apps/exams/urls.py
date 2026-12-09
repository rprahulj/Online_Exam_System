
from django.urls import path
from . import views

app_name = "exams"

urlpatterns = [
    path("student/dashboard/", views.student_dashboard, name="student_dashboard"),
    path("student/available/", views.student_exam_list, name="student_exam_list"),
    path("teacher/dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("create/", views.exam_create, name="exam_create"),
    path("<int:exam_id>/edit/", views.exam_edit, name="exam_edit"),
    path("<int:exam_id>/toggle-publish/", views.exam_toggle_publish, name="exam_toggle_publish"),
    path("<int:exam_id>/attempts/", views.teacher_exam_attempts, name="teacher_exam_attempts"),
]