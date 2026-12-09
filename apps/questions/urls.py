
from django.urls import path
from . import views

app_name = "questions"

urlpatterns = [
    path("exam/<int:exam_id>/", views.manage_questions, name="manage_questions"),
    path("<int:question_id>/choices/", views.manage_choices, name="manage_choices"),
    path("choices/<int:choice_id>/delete/", views.delete_choice, name="delete_choice"),
]