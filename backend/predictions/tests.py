import pytest
from rest_framework.test import APIClient

from matches.models import Ball, Match
from .models import Prediction
from .scoring import bucket_for, open_over, points_for, score_over

pytestmark = pytest.mark.django_db


def test_buckets_and_points():
    assert [bucket_for(r) for r in (0, 5, 6, 10, 11, 30)] == ["0-5", "0-5", "6-10", "6-10", "11+", "11+"]
    assert points_for("0-5", "0-5") == 10
    assert points_for("0-5", "6-10") == 3
    assert points_for("11+", "6-10") == 3
    assert points_for("0-5", "11+") == 0


def mk(m, seq, over, runs=1, legal=True, innings=1):
    return Ball.objects.create(match=m, seq=seq, innings=innings, over=over, ball_in_over=1,
                               batter="A", bowler="B", runs=runs, is_legal=legal)


def client(email):
    c = APIClient()
    t = c.post("/api/auth/signup", {"email": email, "password": "Strong#Pass1", "name": email[0]},
               format="json").json()["token"]
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {t}")
    return c


def test_open_over_progression():
    m = Match.objects.create(id="t", team_a="A", team_b="B", max_overs=2)
    assert open_over(m) == (1, 0)
    mk(m, 1, 0)
    assert open_over(m) == (1, 1)
    mk(m, 2, 1)
    assert open_over(m) == (2, 0)          # innings full, next innings


def test_predict_rules():
    m = Match.objects.create(id="t", team_a="A", team_b="B", max_overs=5)
    c = client("a@x.com")
    ok = c.post("/api/matches/t/predictions", {"innings": 1, "over": 0, "bucket": "6-10"}, format="json")
    assert ok.status_code == 201
    dup = c.post("/api/matches/t/predictions", {"innings": 1, "over": 0, "bucket": "0-5"}, format="json")
    assert dup.status_code == 409
    bad = c.post("/api/matches/t/predictions", {"innings": 1, "over": 0, "bucket": "7-9"}, format="json")
    assert bad.status_code == 400
    far = c.post("/api/matches/t/predictions", {"innings": 1, "over": 3, "bucket": "0-5"}, format="json")
    assert far.status_code == 409
    mk(m, 1, 0)                              # over 0 starts -> locked
    late = client("b@x.com").post("/api/matches/t/predictions",
                                  {"innings": 1, "over": 0, "bucket": "0-5"}, format="json")
    assert late.status_code == 409


def test_unauthenticated_cannot_predict():
    Match.objects.create(id="t", team_a="A", team_b="B")
    r = APIClient().post("/api/matches/t/predictions", {"innings": 1, "over": 0, "bucket": "0-5"}, format="json")
    assert r.status_code == 401


def test_scoring_and_leaderboard():
    m = Match.objects.create(id="t", team_a="A", team_b="B")
    a, b, c3 = client("a@x.com"), client("b@x.com"), client("c@x.com")
    for cl, bk in ((a, "6-10"), (b, "11+"), (c3, "0-5")):
        assert cl.post("/api/matches/t/predictions", {"innings": 1, "over": 0, "bucket": bk},
                       format="json").status_code == 201
    for i in range(1, 7):                    # 6 legal balls, 8 runs total -> bucket 6-10
        mk(m, i, 0, runs=1 if i > 2 else 3)
    score_over(m, 1, 0)
    pts = {p.bucket: p.points for p in Prediction.objects.all()}
    assert pts == {"6-10": 10, "11+": 3, "0-5": 3}
    score_over(m, 1, 0)                      # idempotent
    lb = APIClient().get("/api/matches/t/leaderboard").json()["leaderboard"]
    assert lb[0]["points"] == 10 and lb[0]["rank"] == 1 and len(lb) == 3