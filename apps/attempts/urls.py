
from django.urls import path
from . import views

app_name = "attempts"

urlpatterns = [
    path("start/<int:exam_id>/", views.start_attempt, name="start_attempt"),
    path("<int:attempt_id>/take/", views.take_exam, name="take_exam"),
    path("<int:attempt_id>/submit/", views.submit_attempt, name="submit_attempt"),
]