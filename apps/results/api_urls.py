
from django.urls import path
from .api_views import AttemptResultDetailAPIView, StudentAttemptListAPIView

urlpatterns = [
    path("attempts/", StudentAttemptListAPIView.as_view(), name="api_attempt_list"),
    path("attempts/<int:attempt_id>/", AttemptResultDetailAPIView.as_view(), name="api_attempt_detail"),
]