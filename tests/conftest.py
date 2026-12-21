import secrets

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", secrets.token_urlsafe(48))
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:5173")


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def make_book(client):
    def _make(**overrides):
        body = {"title": "Дюна", "author": "Фрэнк Герберт", "year": 1965, "copies": 2} | overrides
        response = client.post("/books", json=body)
        assert response.status_code == 201
        return response.json()

    return _make


@pytest.fixture
def login(client, app):
    def _login(username="reader", password="correct-horse", role="member"):
        if app.state.users.get(username) is None:
            app.state.users.add(username, password, role)
        response = client.post("/auth/token", data={"username": username, "password": password})
        assert response.status_code == 200
        return response.json()

    return _login
