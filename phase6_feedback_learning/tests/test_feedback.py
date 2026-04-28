from pathlib import Path
import sys

from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[1]))

import main
from storage import FeedbackStorage


def build_client_with_tmp_storage(tmp_path: Path) -> TestClient:
    main.storage = FeedbackStorage(data_dir=str(tmp_path / "data"))
    return TestClient(main.app)


def test_capture_feedback_and_analytics(tmp_path: Path) -> None:
    client = build_client_with_tmp_storage(tmp_path)

    implicit_payload = {
        "session_id": "s1",
        "event_type": "click",
        "restaurant_name": "Spice House",
        "dwell_time_seconds": 11.5,
    }
    explicit_payload = {
        "session_id": "s1",
        "restaurant_name": "Spice House",
        "feedback_type": "like",
    }

    r1 = client.post("/feedback/implicit", json=implicit_payload)
    r2 = client.post("/feedback/explicit", json=explicit_payload)
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json()["status"] == "accepted"
    assert r2.json()["status"] == "accepted"

    analytics = client.get("/feedback/analytics")
    assert analytics.status_code == 200
    body = analytics.json()
    assert body["implicit_events"] == 1
    assert body["explicit_events"] == 1
    assert body["clicks"] == 1
    assert body["likes"] == 1
    assert "Spice House" in body["top_restaurants_by_engagement"]


def test_tuning_endpoint_returns_recommendations(tmp_path: Path) -> None:
    client = build_client_with_tmp_storage(tmp_path)
    response = client.get("/feedback/tuning")
    assert response.status_code == 200
    body = response.json()
    assert len(body["ranking_adjustments"]) >= 1
    assert len(body["prompt_adjustments"]) >= 1
