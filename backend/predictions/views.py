from django.db import IntegrityError, transaction
from django.db.models import Count, Sum
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from matches.models import Ball, Match
from matches.views import _match_or_404
from .models import Prediction
from .scoring import BUCKETS, open_over


@api_view(["GET"])
@permission_classes([AllowAny])
def open_over_view(request, match_id):
    innings, over = open_over(_match_or_404(match_id))
    return Response({"innings": innings, "over": over, "buckets": BUCKETS})


@api_view(["POST"])
def predict(request, match_id):
    _match_or_404(match_id)
    try:
        innings = int(request.data.get("innings"))
        over = int(request.data.get("over"))
    except (TypeError, ValueError):
        return Response({"detail": "innings and over must be integers."}, status=400)
    bucket = request.data.get("bucket")
    if bucket not in BUCKETS:
        return Response({"detail": "bucket must be one of 0-5, 6-10, 11+."}, status=400)

    with transaction.atomic():
        # same row lock the simulator takes, so a ball can't slip in mid-check
        m = Match.objects.select_for_update().get(pk=match_id)
        if Ball.objects.filter(match=m, innings=innings, over=over).exists():
            return Response({"detail": "This over has already started. Predictions are locked."}, status=409)
        if (innings, over) != open_over(m):
            return Response({"detail": "You can only predict the next over.",
                             "open": dict(zip(("innings", "over"), open_over(m)))}, status=409)
        try:
            p = Prediction.objects.create(user=request.user, match=m, innings=innings,
                                          over=over, bucket=bucket)
        except IntegrityError:
            return Response({"detail": "You already predicted this over."}, status=409)
    return Response({"id": p.id, "innings": innings, "over": over, "bucket": bucket}, status=201)


@api_view(["GET"])
def my_predictions(request, match_id):
    qs = Prediction.objects.filter(user=request.user, match_id=match_id).order_by("-id")[:50]
    return Response({"predictions": [
        {"innings": p.innings, "over": p.over, "bucket": p.bucket, "points": p.points} for p in qs]})


@api_view(["GET"])
@permission_classes([AllowAny])
def leaderboard(request, match_id):
    _match_or_404(match_id)
    rows = (Prediction.objects.filter(match_id=match_id, points__isnull=False)
            .values("user_id", "user__name")
            .annotate(points=Sum("points"), scored=Count("id"))
            .order_by("-points", "user__name")[:50])
    return Response({"leaderboard": [
        {"rank": i + 1, "userId": r["user_id"], "name": r["user__name"],
         "points": r["points"], "predictions": r["scored"]} for i, r in enumerate(rows)]})