# matches/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("matches", views.matches_list),
    path("matches/<str:match_id>", views.match_detail),
    path("matches/<str:match_id>/balls", views.balls_since),
    path("matches/<str:match_id>/simulate", views.simulate),
]