from pathlib import Path
import sys

from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[1]))

from main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "prompt_version" in body
    assert "model_version" in body


def test_recommend_fallback_when_phase4_unavailable() -> None:
    payload = {
        "preference_payload": {"mandatory_filters": {"location": "bangalore"}},
        "top_n": 2,
        "candidates": [
            {
                "restaurant_name": "Spice House",
                "location": "bangalore",
                "cuisine": "north-indian",
                "rating": 4.6,
                "cost_for_two": 900,
                "relevance_score": 0.91,
            },
            {
                "restaurant_name": "Curry Court",
                "location": "bangalore",
                "cuisine": "north-indian",
                "rating": 4.3,
                "cost_for_two": 700,
                "relevance_score": 0.88,
            },
        ],
    }
    response = client.post("/recommend", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["fallback_used"] is True
    assert len(body["recommendations"]) == 2
    assert body["recommendations"][0]["source"] == "fallback"


def test_metrics_endpoint_returns_counters() -> None:
    response = client.get("/metrics")
    assert response.status_code == 200
    body = response.json()
    assert "requests_total" in body
    assert "recommendations_total" in body
