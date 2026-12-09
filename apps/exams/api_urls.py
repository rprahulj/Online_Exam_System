
from django.urls import path
from .api_views import AvailableExamListAPIView

urlpatterns = [
    path("available/", AvailableExamListAPIView.as_view(), name="api_available_exams"),
]