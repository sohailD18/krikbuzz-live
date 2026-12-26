import random

from asgiref.sync import sync_to_async
from channels.layers import get_channel_layer
from django.db import transaction

from predictions.scoring import over_is_complete, score_over

from .models import Ball, Match

BATTERS = ["Rohit", "Gill", "Kohli", "Iyer", "Pant", "Jadeja"]
BOWLERS = ["Starc", "Cummins", "Hazlewood", "Zampa", "Lyon"]


def group_name(match_id):
    return f"match_{match_id}"


def _next_delivery():
    r = random.random()
    if r < 0.05:
        return dict(runs=0, extras=1, extra_type="wide", is_legal=False, wicket=False)
    if r < 0.08:
        return dict(runs=random.choice([0, 1, 4]), extras=1, extra_type="noball",
                    is_legal=False, wicket=False)
    if r < 0.13:
        return dict(runs=0, extras=0, extra_type="", is_legal=True, wicket=True)
    runs = random.choices([0, 1, 2, 3, 4, 6], weights=[30, 30, 10, 2, 16, 12])[0]
    return dict(runs=runs, extras=0, extra_type="", is_legal=True, wicket=False)


@transaction.atomic
def create_next_ball(match_id="demo"):
    """Row lock keeps seq unique and gap-free. seq never resets."""
    m = Match.objects.select_for_update().get(pk=match_id)

    last = m.balls.order_by("-seq").first()
    innings = last.innings if last else 1
    legal = (last.over * 6 + (last.ball_in_over if last.is_legal else last.ball_in_over - 1)) if last else 0

    if legal >= m.max_overs * 6:
        innings, legal = innings + 1, 0

    d = _next_delivery()
    over = legal // 6
    ball_in_over = min(legal % 6 + 1, 6)

    m.last_seq += 1
    m.save(update_fields=["last_seq"])
    ball = Ball.objects.create(
        match=m, seq=m.last_seq, innings=innings, over=over, ball_in_over=ball_in_over,
        batter=random.choice(BATTERS), bowler=BOWLERS[over % len(BOWLERS)], **d)

    # score predictions right after the sixth legal ball, in the same transaction
    if ball.is_legal and ball.ball_in_over == 6 and over_is_complete(m, innings, over):
        score_over(m, innings, over)
    return ball


async def broadcast_ball(ball_dict, match_id="demo"):
    layer = get_channel_layer()
    await layer.group_send(group_name(match_id), {"type": "ball.event", "payload": ball_dict})


create_next_ball_async = sync_to_async(create_next_ball)