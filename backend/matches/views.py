from asgiref.sync import async_to_sync
from .services import broadcast_ball, create_next_ball

from accounts.permissions import IsAdmin

from django.db.models import Max
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from .models import Ball, Match
from .scoreboard import scoreboard

from rest_framework.permissions import AllowAny

def _match_or_404(match_id):
    try:
        return Match.objects.get(pk=match_id)
    except Match.DoesNotExist:
        raise NotFound("Match not found")


def match_summary(m):
    balls = list(m.balls.all())
    innings_nums = sorted({b.innings for b in balls}) or [1]
    return {
        "id": m.id, "teamA": m.team_a, "teamB": m.team_b, "status": m.status,
        "lastSeq": m.last_seq,
        "scoreboard": {str(i): scoreboard(balls, i) for i in innings_nums},
    }


@api_view(["GET"])
@permission_classes([AllowAny])
def matches_list(request):
    return Response({"matches": [match_summary(m) for m in Match.objects.all()]})


@api_view(["GET"])
@permission_classes([AllowAny])
def match_detail(request, match_id):
    return Response(match_summary(_match_or_404(match_id)))


@api_view(["GET"])
@permission_classes([AllowAny])
def balls_since(request, match_id):
    m = _match_or_404(match_id)
    try:
        since = int(request.query_params.get("since", 0))
    except ValueError:
        since = 0
    qs = Ball.objects.filter(match=m, seq__gt=since).order_by("seq")[:1000]
    return Response({"balls": [b.to_dict() for b in qs]})

@api_view(["POST"])
@permission_classes([IsAdmin])
def simulate(request, match_id):
    _match_or_404(match_id)
    ball = create_next_ball(match_id)
    async_to_sync(broadcast_ball)(ball.to_dict(), match_id)
    return Response(ball.to_dict(), status=201)