import pytest
from pydantic import ValidationError
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from models import UserPreferenceRequest, build_preference_payload


def valid_request_data() -> dict:
    return {
        "location": "Bengaluru",
        "budget_min": 400,
        "budget_max": 900,
        "cuisine": "North Indian",
        "minimum_rating": 4.2,
        "family_friendly": True,
        "dietary_tags": ["Jain", "Vegetarian", "jain"],
    }


def test_accepts_valid_request_and_normalizes_fields() -> None:
    request = UserPreferenceRequest(**valid_request_data())

    assert request.location == "bangalore"
    assert request.cuisine == "north-indian"
    assert request.dietary_tags == ["jain", "vegetarian"]


def test_rejects_invalid_budget_range() -> None:
    data = valid_request_data()
    data["budget_min"] = 1000
    data["budget_max"] = 500

    with pytest.raises(ValidationError):
        UserPreferenceRequest(**data)


def test_rejects_rating_above_five() -> None:
    data = valid_request_data()
    data["minimum_rating"] = 5.5

    with pytest.raises(ValidationError):
        UserPreferenceRequest(**data)


def test_rejects_empty_cuisine() -> None:
    data = valid_request_data()
    data["cuisine"] = "   "

    with pytest.raises(ValidationError):
        UserPreferenceRequest(**data)


def test_rejects_invalid_location_token() -> None:
    data = valid_request_data()
    data["location"] = "N/A"

    with pytest.raises(ValidationError):
        UserPreferenceRequest(**data)


def test_build_preference_payload_excludes_missing_optional_values() -> None:
    data = valid_request_data()
    data.pop("family_friendly")
    data["dietary_tags"] = []
    request = UserPreferenceRequest(**data)
    payload = build_preference_payload(request)

    assert payload.mandatory_filters["location"] == "bangalore"
    assert payload.mandatory_filters["budget_range"] == {
        "min_cost_for_two": 400,
        "max_cost_for_two": 900,
    }
    assert "family_friendly" not in payload.optional_preferences
    assert "dietary_tags" not in payload.optional_preferences
