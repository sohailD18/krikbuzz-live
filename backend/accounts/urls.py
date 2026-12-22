# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("health", views.health),
    path("auth/signup", views.signup),
    path("auth/login", views.login),
    path("auth/me", views.me),
    path("auth/admin-ping", views.admin_ping),
]