import pytest
from rest_framework.test import APIClient

from matches.models import Ball, Match
from .ask import answer
from .commentary import _consistent, template

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def no_llm(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


def mk(m, seq, batter, bowler, runs=0, wicket=False, extras=0, legal=True):
    return Ball.objects.create(match=m, seq=seq, innings=1, over=0, ball_in_over=1, batter=batter,
                               bowler=bowler, runs=runs, extras=extras, is_legal=legal, wicket=wicket)


def seeded():
    m = Match.objects.create(id="t", team_a="India", team_b="Australia")
    mk(m, 1, "Kohli", "Starc", runs=6)
    mk(m, 2, "Kohli", "Starc", runs=4)
    mk(m, 3, "Gill", "Starc", runs=1)
    mk(m, 4, "Gill", "Zampa", wicket=True)
    mk(m, 5, "Gill", "Zampa", extras=1, legal=False)
    return m


def test_top_scorer_and_wickets_come_from_data():
    m = seeded()
    assert "Kohli" in answer(m, "Who is the top scorer?")[0] and "10 runs" in answer(m, "Who is the top scorer?")[0]
    assert "Zampa" in answer(m, "Who took the most wickets?")[0]
    assert "12 for 1" in answer(m, "What is the score?")[0]      # 10 + 1 + 1 extra


def test_refuses_what_data_cannot_answer():
    m = seeded()
    assert "can't answer" in answer(m, "Who will win the match?")[0]
    assert "no data for Dhoni" in answer(m, "How many runs did Dhoni score?")[0]


def test_commentary_template_and_guard():
    b = {"batter": "Kohli", "bowler": "Starc", "runs": 4, "extras": 0, "extraType": "", "wicket": False}
    assert "FOUR" in template(b)
    assert not _consistent("Kohli hits a SIX!", b)           # contradicts the ball
    assert not _consistent("Kohli smashes 99 runs", b)       # invented number
    assert _consistent("Kohli drives Starc for four", b)


def test_ask_endpoint_requires_login_and_returns_answer():
    seeded()
    assert APIClient().post("/api/matches/t/ask", {"question": "score?"}, format="json").status_code == 401
    c = APIClient()
    tok = c.post("/api/auth/signup", {"email": "q@x.com", "password": "Strong#Pass1", "name": "Q"},
                 format="json").json()["token"]
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {tok}")
    r = c.post("/api/matches/t/ask", {"question": "Who is the top scorer?"}, format="json")
    assert r.status_code == 200 and "Kohli" in r.json()["answer"]