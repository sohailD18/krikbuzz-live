from django.urls import path
from . import views

urlpatterns = [
    path("matches/<str:match_id>/predictions", views.predict),
    path("matches/<str:match_id>/predictions/open", views.open_over_view),
    path("matches/<str:match_id>/predictions/mine", views.my_predictions),
    path("matches/<str:match_id>/leaderboard", views.leaderboard),
]