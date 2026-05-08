"""
brew-lab/backend/tests/conftest.py
Pytest fixtures for Brew Lab backend tests.
"""

import os
from unittest.mock import patch, MagicMock

import pytest
from fastapi.testclient import TestClient

os.environ["ANTHROPIC_API_KEY"] = "test-key-fake-not-real"
os.environ["ALLOWED_ORIGIN"] = "http://localhost:5173"

from main import app


@pytest.fixture
def client():
    """Test client with mocked Claude API calls."""
    with patch("main.client") as mock_client:
        mock_client.messages.create = MagicMock()
        yield TestClient(app)


@pytest.fixture
def mock_claude_success(client):
    """Mock Claude returning valid drink JSON."""
    with patch("main.client") as mock:
        mock.messages.create.return_value = MagicMock(
            content=[MagicMock(type="text", text='''{
  "drinks": [
    {
      "name": "Velvet Matcha Cloud",
      "base": "matcha",
      "description": "A smooth matcha latte with vanilla and oat milk foam.",
      "ingredients": [
        {"item": "matcha powder", "amount": "2 tsp"},
        {"item": "oat milk", "amount": "200ml"},
        {"item": "vanilla syrup", "amount": "1 tbsp"}
      ],
      "steps": ["Whisk matcha with hot water.", "Steam oat milk.", "Combine and top with foam."],
      "flavour_profile": ["creamy", "sweet", "earthy"],
      "best_served": "iced"
    },
    {
      "name": "Midnight Espresso",
      "base": "coffee",
      "description": "A bold espresso with dark chocolate and a hint of cinnamon.",
      "ingredients": [
        {"item": "espresso", "amount": "2 shots"},
        {"item": "dark chocolate", "amount": "20g"},
        {"item": "cinnamon", "amount": "1 pinch"}
      ],
      "steps": ["Pull espresso shots.", "Melt chocolate.", "Combine and dust with cinnamon."],
      "flavour_profile": ["bold", "bitter", "spiced"],
      "best_served": "hot"
    }
  ]
}''')]
        )
        yield mock


@pytest.fixture
def mock_claude_off_topic(client):
    """Mock Claude rejecting an off-topic prompt."""
    with patch("main.client") as mock:
        mock.messages.create.return_value = MagicMock(
            content=[MagicMock(type="text", text='{"error": "I only know coffee and matcha. Tell me your mood or flavour preference!"}')]
        )
        yield mock


@pytest.fixture
def mock_claude_bad_json(client):
    """Mock Claude returning unparseable response."""
    with patch("main.client") as mock:
        mock.messages.create.return_value = MagicMock(
            content=[MagicMock(type="text", text="Here are some drinks for you...")]
        )
        yield mock
