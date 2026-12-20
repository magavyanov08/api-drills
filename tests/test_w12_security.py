from datetime import timedelta

import jwt
import pytest

from app.security import ALGORITHM, create_token, hash_password, secret_key, verify_password


def test_09_password_hash_is_salted_and_verifiable():
    first = hash_password("correct-horse")
    second = hash_password("correct-horse")
    assert first != second
    assert first.startswith("$2b$")
    assert verify_password("correct-horse", first)
    assert not verify_password("wrong-horse", first)


def test_10_secret_key_is_required(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "short")
    with pytest.raises(RuntimeError):
        secret_key()


def test_11_register_and_login(client):
    response = client.post("/auth/register", json={"username": "aigerim", "password": "correct-horse"})
    assert response.status_code == 201
    assert response.json() == {"username": "aigerim", "role": "member"}
    assert client.post("/auth/register", json={"username": "AIGERIM", "password": "another-pass"}).status_code == 409
    assert client.post("/auth/register", json={"username": "x", "password": "short"}).status_code == 422
    bad = client.post("/auth/token", data={"username": "aigerim", "password": "wrong-horse"})
    assert bad.status_code == 401
    assert bad.headers["www-authenticate"] == "Bearer"
    tokens = client.post("/auth/token", data={"username": "aigerim", "password": "correct-horse"}).json()
    claims = jwt.decode(tokens["access_token"], secret_key(), algorithms=[ALGORITHM])
    assert claims["sub"] == "aigerim"
    assert claims["role"] == "member"
    assert claims["exp"] - claims["iat"] == 15 * 60


def test_12_protected_route_requires_valid_token(client, login):
    assert client.get("/me").status_code == 401
    assert client.get("/me", headers={"Authorization": "Bearer garbage"}).json()["code"] == "invalid_token"
    forged = jwt.encode({"sub": "reader", "type": "access", "exp": 9999999999}, "x" * 40, algorithm=ALGORITHM)
    assert client.get("/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401
    tokens = login()
    response = client.get("/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert response.json() == {"username": "reader", "role": "member"}


def test_13_expired_and_wrong_type_tokens_rejected(client, login):
    login()
    expired = create_token("reader", "member", ttl=timedelta(seconds=-1))
    response = client.get("/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401
    assert response.json()["code"] == "token_expired"
    refresh = create_token("reader", "member", kind="refresh")
    assert client.get("/me", headers={"Authorization": f"Bearer {refresh}"}).status_code == 401


def test_14_refresh_issues_new_pair(client, login):
    tokens = login()
    response = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert response.status_code == 200
    assert client.get("/me", headers={"Authorization": f"Bearer {response.json()['access_token']}"}).status_code == 200
    assert client.post("/auth/refresh", json={"refresh_token": tokens["access_token"]}).status_code == 401


def test_15_roles(client, login):
    member = login("reader", "correct-horse", "member")
    librarian = login("librarian", "staff-password", "librarian")
    forbidden = client.get("/admin/stats", headers={"Authorization": f"Bearer {member['access_token']}"})
    assert forbidden.status_code == 403
    assert forbidden.json()["code"] == "forbidden"
    allowed = client.get("/admin/stats", headers={"Authorization": f"Bearer {librarian['access_token']}"})
    assert allowed.json() == {"books": 0}


@pytest.mark.parametrize("payload", ["' OR 1=1 --", "%' OR hidden = 1 --", "%", "_"])
def test_16_search_is_safe_from_sql_injection(client, payload):
    response = client.get("/search", params={"q": payload})
    assert response.status_code == 200
    assert response.json() == []


def test_17_search_finds_visible_books_only(client):
    assert client.get("/search", params={"q": "Дю"}).json() == [{"id": 1, "title": "Дюна"}]
    assert client.get("/search", params={"q": "Служебная"}).json() == []


def test_18_cors_allows_only_configured_origin(client):
    ok = client.options(
        "/books",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert ok.headers["access-control-allow-origin"] == "http://localhost:5173"
    denied = client.options(
        "/books",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in denied.headers
    simple = client.get("/books", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in simple.headers
