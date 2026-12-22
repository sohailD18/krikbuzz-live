import pytest
from rest_framework.test import APIClient

from .models import Ball, Match
from .scoreboard import format_overs, scoreboard

pytestmark = pytest.mark.django_db


def mk(match, seq, runs=0, extras=0, legal=True, wicket=False, innings=1, over=0, bio=1):
    return Ball.objects.create(
        match=match, seq=seq, innings=innings, over=over, ball_in_over=bio,
        batter="A", bowler="B", runs=runs, extras=extras,
        is_legal=legal, wicket=wicket, extra_type="" if legal else "wide")


def test_format_overs():
    assert format_overs(0) == "0.0" and format_overs(6) == "1.0" and format_overs(13) == "2.1"


def test_wide_does_not_count_as_legal_ball():
    m = Match.objects.create(id="t", team_a="A", team_b="B")
    mk(m, 1, runs=4)
    mk(m, 2, extras=1, legal=False)          # wide
    mk(m, 3, runs=1)
    sb = scoreboard(m.balls.all())
    assert sb["runs"] == 6 and sb["legalBalls"] == 2 and sb["overs"] == "0.2"


def test_wickets_and_run_rate():
    m = Match.objects.create(id="t", team_a="A", team_b="B")
    for i in range(1, 7):
        mk(m, i, runs=2, wicket=(i == 6), bio=i)
    sb = scoreboard(m.balls.all())
    assert sb["wickets"] == 1 and sb["overs"] == "1.0" and sb["runRate"] == 12.0


def test_empty_scoreboard():
    assert scoreboard([])["runRate"] == 0.0


def test_innings_are_separate():
    m = Match.objects.create(id="t", team_a="A", team_b="B")
    mk(m, 1, runs=6, innings=1)
    mk(m, 2, runs=4, innings=2)
    assert scoreboard(m.balls.all(), 2)["runs"] == 4


def test_balls_since_returns_only_newer_in_order():
    m = Match.objects.create(id="t", team_a="A", team_b="B")
    for i in range(1, 6):
        mk(m, i, runs=1, bio=i)
    c = APIClient(); c.credentials()
    token = c.post("/api/auth/signup", {"email": "z@x.com", "password": "Strong#Pass1", "name": "Z"},
                   format="json").json()["token"]
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    r = c.get("/api/matches/t/balls?since=3").json()["balls"]
    assert [b["seq"] for b in r] == [4, 5]


def test_unknown_match_404():
    c = APIClient()
    token = c.post("/api/auth/signup", {"email": "y@x.com", "password": "Strong#Pass1", "name": "Y"},
                   format="json").json()["token"]
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    assert c.get("/api/matches/nope/balls").status_code == 404