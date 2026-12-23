# config/urls.py
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("accounts.urls")),
    path("api/", include("matches.urls")),
    path("api/", include("predictions.urls")),
    path("api/", include("chat.urls")),
    path("api/", include("ai.urls")),
]