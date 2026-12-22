import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db
c = APIClient()
CREDS = {"email": "a@x.com", "password": "Strong#Pass1", "name": "Asha"}


def test_health():
    r = c.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_signup_returns_token_and_user():
    r = c.post("/api/auth/signup", CREDS, format="json")
    assert r.status_code == 201
    assert r.json()["token"] and r.json()["user"]["role"] == "fan"


def test_signup_cannot_self_assign_admin():
    r = c.post("/api/auth/signup", {**CREDS, "role": "admin"}, format="json")
    assert r.json()["user"]["role"] == "fan"


def test_duplicate_email_rejected():
    c.post("/api/auth/signup", CREDS, format="json")
    assert c.post("/api/auth/signup", CREDS, format="json").status_code == 400


def test_login_ok_and_bad_password():
    c.post("/api/auth/signup", CREDS, format="json")
    ok = c.post("/api/auth/login", {"email": CREDS["email"], "password": CREDS["password"]}, format="json")
    assert ok.status_code == 200 and "token" in ok.json()
    bad = c.post("/api/auth/login", {"email": CREDS["email"], "password": "wrong"}, format="json")
    assert bad.status_code == 401


def test_admin_guard():
    token = c.post("/api/auth/signup", CREDS, format="json").json()["token"]
    fan = APIClient(); fan.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    assert fan.get("/api/auth/admin-ping").status_code == 403
    assert APIClient().get("/api/auth/admin-ping").status_code == 401
    from accounts.models import User
    User.objects.filter(email=CREDS["email"]).update(role="admin")
    assert fan.get("/api/auth/admin-ping").status_code == 200