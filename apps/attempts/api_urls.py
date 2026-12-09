
from django.urls import path
from .api_views import SaveAnswerAPIView, StartAttemptAPIView, SubmitAttemptAPIView

urlpatterns = [
    path("start/<int:exam_id>/", StartAttemptAPIView.as_view(), name="api_start_attempt"),
    path("<int:attempt_id>/save-answer/", SaveAnswerAPIView.as_view(), name="api_save_answer"),
    path("<int:attempt_id>/submit/", SubmitAttemptAPIView.as_view(), name="api_submit_attempt"),
]