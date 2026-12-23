import pytest
from rest_framework.test import APIClient

from matches.models import Match
from .ratelimit import allow
from .moderation import is_abusive

pytestmark = pytest.mark.django_db


def client(email):
    c = APIClient()
    t = c.post("/api/auth/signup", {"email": email, "password": "Strong#Pass1", "name": "U"},
               format="json").json()["token"]
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {t}")
    return c


def test_moderation_words():
    assert is_abusive("you are an idiot")
    assert is_abusive("what a st0pid call".replace("st0pid", "stupid"))
    assert is_abusive("f u c k".replace(" ", "")) 
    assert not is_abusive("great six by Kohli!")
    assert not is_abusive("class act")          # no substring false positive


def test_rate_limit_unit():
    assert all(allow("u", now=t) for t in (0, 1, 2, 3, 4))
    assert not allow("u", now=5)
    assert allow("u", now=10.5)


def test_post_ok_blocked_and_limited():
    Match.objects.create(id="t", team_a="A", team_b="B")
    c = client("c1@x.com")
    assert c.post("/api/matches/t/chat", {"text": "hello"}, format="json").status_code == 201
    assert c.post("/api/matches/t/chat", {"text": "you idiot"}, format="json").status_code == 422
    for _ in range(3):
        c.post("/api/matches/t/chat", {"text": "ok"}, format="json")
    assert c.post("/api/matches/t/chat", {"text": "again"}, format="json").status_code == 429


def test_chat_requires_login():
    Match.objects.create(id="t", team_a="A", team_b="B")
    assert APIClient().post("/api/matches/t/chat", {"text": "hi"}, format="json").status_code == 401