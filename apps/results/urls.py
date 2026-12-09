
from django.urls import path
from . import views

app_name = "results"

urlpatterns = [
    path("", views.attempt_list, name="attempt_list"),
    path("<int:attempt_id>/", views.attempt_detail, name="attempt_detail"),
]