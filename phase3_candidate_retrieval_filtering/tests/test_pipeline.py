import json
from pathlib import Path
import sys

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from pipeline import apply_filters, score_and_select_candidates


def sample_restaurants() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "restaurant_name": "Spice House",
                "restaurant_name_canonical": "spice house",
                "location": "bangalore",
                "cuisine": "north-indian",
                "cost_for_two": 800,
                "rating": 4.5,
                "family_friendly": True,
            },
            {
                "restaurant_name": "Fast Bites",
                "restaurant_name_canonical": "fast bites",
                "location": "bangalore",
                "cuisine": "fast-food",
                "cost_for_two": 500,
                "rating": 4.2,
                "family_friendly": False,
            },
            {
                "restaurant_name": "Royal Dine",
                "restaurant_name_canonical": "royal dine",
                "location": "mumbai",
                "cuisine": "north-indian",
                "cost_for_two": 900,
                "rating": 4.7,
                "family_friendly": True,
            },
        ]
    )


def sample_preferences() -> dict:
    return {
        "mandatory_filters": {
            "location": "bangalore",
            "budget_range": {"min_cost_for_two": 600, "max_cost_for_two": 1000},
            "cuisine": "north-indian",
            "minimum_rating": 4.0,
        },
        "optional_preferences": {"family_friendly": True},
    }


def test_apply_filters_returns_only_matching_candidates() -> None:
    restaurants = sample_restaurants()
    preferences = sample_preferences()

    filtered, report = apply_filters(restaurants, preferences)

    assert len(filtered) == 1
    assert filtered.iloc[0]["restaurant_name"] == "Spice House"
    assert report.after_location_filter == 2
    assert report.after_budget_filter == 1
    assert report.after_cuisine_filter == 1
    assert report.after_rating_filter == 1


def test_score_and_select_candidates_orders_by_relevance() -> None:
    restaurants = sample_restaurants()
    preferences = sample_preferences()
    filtered, _ = apply_filters(restaurants, preferences)

    ranked = score_and_select_candidates(filtered, preferences, top_k=5)

    assert len(ranked) == 1
    assert ranked.iloc[0]["restaurant_name"] == "Spice House"
    assert ranked.iloc[0]["relevance_score"] > 0


def test_handles_multiple_matches_and_top_k() -> None:
    restaurants = sample_restaurants()
    restaurants.loc[len(restaurants)] = {
        "restaurant_name": "Curry Court",
        "restaurant_name_canonical": "curry court",
        "location": "bangalore",
        "cuisine": "north-indian",
        "cost_for_two": 700,
        "rating": 4.1,
        "family_friendly": True,
    }
    preferences = sample_preferences()

    filtered, _ = apply_filters(restaurants, preferences)
    ranked = score_and_select_candidates(filtered, preferences, top_k=1)

    assert len(ranked) == 1
    assert ranked.iloc[0]["restaurant_name"] == "Spice House"


def test_preferences_payload_shape_from_file(tmp_path: Path) -> None:
    payload = sample_preferences()
    path = tmp_path / "preferences.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    loaded = json.loads(path.read_text(encoding="utf-8"))

    assert "mandatory_filters" in loaded
    assert "budget_range" in loaded["mandatory_filters"]
