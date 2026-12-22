from django.db.models import Sum

from matches.models import Ball
from .models import Prediction

BUCKETS = ["0-5", "6-10", "11+"]


def bucket_for(runs):
    return "0-5" if runs <= 5 else "6-10" if runs <= 10 else "11+"


def points_for(predicted, actual):
    diff = abs(BUCKETS.index(predicted) - BUCKETS.index(actual))
    return 10 if diff == 0 else 3 if diff == 1 else 0


def open_over(match):
    """(innings, over) fans may predict right now."""
    last = match.balls.order_by("-seq").first()
    if last is None:
        return 1, 0
    if last.over + 1 >= match.max_overs:
        return last.innings + 1, 0
    return last.innings, last.over + 1


def over_runs(match, innings, over):
    agg = Ball.objects.filter(match=match, innings=innings, over=over).aggregate(
        r=Sum("runs"), e=Sum("extras"))
    return (agg["r"] or 0) + (agg["e"] or 0)


def over_is_complete(match, innings, over):
    return Ball.objects.filter(match=match, innings=innings, over=over, is_legal=True).count() >= 6


def score_over(match, innings, over):
    """Score every unscored prediction for this over. Safe to call twice."""
    actual = bucket_for(over_runs(match, innings, over))
    n = 0
    for p in Prediction.objects.filter(match=match, innings=innings, over=over, points__isnull=True):
        p.points = points_for(p.bucket, actual)
        p.save(update_fields=["points"])
        n += 1
    return n