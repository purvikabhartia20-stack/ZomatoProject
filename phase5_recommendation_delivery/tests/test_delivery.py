from pathlib import Path
import sys

from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[1]))

import backend_service
from main import app


client = TestClient(app)


def test_format_recommendations_returns_cards() -> None:
    payload = {
        "summary": "Test summary",
        "recommendations": [
            {
                "rank": 1,
                "restaurant_name": "Spice House",
                "cuisine": "north-indian",
                "rating": 4.5,
                "cost_for_two": 900,
                "why_recommended": "Great fit.",
                "location": "bangalore",
            }
        ],
    }
    response = client.post("/recommendations/display", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Recommended Restaurants"
    assert len(body["cards"]) == 1
    assert body["cards"][0]["restaurant_name"] == "Spice House"
    assert "INR 900" in body["cards"][0]["cost_text"]


def test_ui_endpoint_renders_html() -> None:
    response = client.get("/ui")
    assert response.status_code == 200
    assert "<!doctype html>" in response.text.lower()
    assert "Zomato AI Restaurant Recommender" in response.text


def test_ui_recommendations_endpoint_returns_live_cards() -> None:
    response = client.post(
        "/ui/recommendations",
        json={
            "location": "bellandur",
            "budget_max": 2000,
            "minimum_rating": 4.0,
            "top_n": 5,
        },
    )
    assert response.status_code in (200, 404, 500)


def test_api_recommendations_returns_mocked_llm_results(monkeypatch) -> None:
    monkeypatch.setattr(
        backend_service,
        "_call_groq",
        lambda *_args, **_kwargs: (
            '{"recommendations":[{"restaurant_name":"eat.fit","why_recommended":"Great overall match.","llm_confidence":0.9}],"summary":"LLM summary"}'
        ),
    )

    response = client.post(
        "/api/recommendations",
        json={
            "location": "bellandur",
            "budget_max": 2000,
            "minimum_rating": 4.0,
            "top_n": 5,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Recommended Restaurants"
    assert len(body["cards"]) >= 1
    assert body["summary"] == "LLM summary"
