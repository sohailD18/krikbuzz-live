# ai/urls.py
from django.urls import path
from . import views

urlpatterns = [path("matches/<str:match_id>/ask", views.ask)]