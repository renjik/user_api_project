from django.urls import path
from .views import UserUploadAPIView

urlpatterns = [
    path('upload/', UserUploadAPIView.as_view(), name='user-upload'),
]