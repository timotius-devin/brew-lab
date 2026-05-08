"""
brew-lab/backend/tests/test_drinks.py
Tests for the POST /api/drinks endpoint.
"""

import pytest


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json() == {"status": "ok"}


class TestDrinksEndpoint:
    def test_valid_prompt_returns_drinks(self, client, mock_claude_success):
        res = client.post("/api/drinks", json={"prompt": "I want something sweet and iced"})
        assert res.status_code == 200
        data = res.json()
        assert "drinks" in data
        assert len(data["drinks"]) == 2
        assert data["drinks"][0]["name"] == "Velvet Matcha Cloud"
        assert data["drinks"][0]["base"] == "matcha"

    def test_off_topic_prompt_rejected(self, client, mock_claude_off_topic):
        res = client.post("/api/drinks", json={"prompt": "Tell me about quantum physics"})
        assert res.status_code == 400
        assert "I only know coffee and matcha" in res.json()["detail"]

    def test_empty_prompt_rejected(self, client):
        res = client.post("/api/drinks", json={"prompt": ""})
        assert res.status_code == 422

    def test_prompt_too_long_rejected(self, client):
        res = client.post("/api/drinks", json={"prompt": "a" * 301})
        assert res.status_code == 422

    def test_missing_prompt_rejected(self, client):
        res = client.post("/api/drinks", json={})
        assert res.status_code == 422

    def test_bad_json_from_claude_returns_422(self, client, mock_claude_bad_json):
        res = client.post("/api/drinks", json={"prompt": "I want coffee"})
        assert res.status_code == 422

    def test_cors_preflight_allowed(self, client):
        res = client.options(
            "/api/drinks",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert res.status_code == 200
        assert res.headers.get("access-control-allow-origin") == "http://localhost:5173"
