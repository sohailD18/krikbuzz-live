from django.urls import path
from . import views

urlpatterns = [
    path("matches/<str:match_id>/chat", views.post_chat),
    path("matches/<str:match_id>/chat/recent", views.recent_chat),
]