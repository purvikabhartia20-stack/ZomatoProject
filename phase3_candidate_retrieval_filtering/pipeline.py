import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd


REQUIRED_RESTAURANT_COLUMNS = [
    "restaurant_name",
    "restaurant_name_canonical",
    "location",
    "cuisine",
    "cost_for_two",
    "rating",
]


def normalize_text(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    return " ".join(str(value).strip().lower().split())


@dataclass
class RetrievalReport:
    source_rows: int = 0
    after_location_filter: int = 0
    after_budget_filter: int = 0
    after_cuisine_filter: int = 0
    after_rating_filter: int = 0
    shortlisted_rows: int = 0

    def to_dict(self) -> Dict[str, int]:
        return {
            "source_rows": self.source_rows,
            "after_location_filter": self.after_location_filter,
            "after_budget_filter": self.after_budget_filter,
            "after_cuisine_filter": self.after_cuisine_filter,
            "after_rating_filter": self.after_rating_filter,
            "shortlisted_rows": self.shortlisted_rows,
        }


def load_restaurants(source: str) -> pd.DataFrame:
    source_path = Path(source)
    if not source_path.exists():
        raise FileNotFoundError(f"Restaurant dataset not found: {source}")

    if source_path.suffix == ".csv":
        return pd.read_csv(source_path)
    if source_path.suffix in {".json", ".jsonl"}:
        return pd.read_json(source_path, lines=source_path.suffix == ".jsonl")
    if source_path.suffix == ".parquet":
        return pd.read_parquet(source_path)
    raise ValueError("Unsupported restaurant format. Use .csv, .json/.jsonl, or .parquet.")


def load_preferences(preferences_path: str) -> Dict:
    path = Path(preferences_path)
    if not path.exists():
        raise FileNotFoundError(f"Preferences file not found: {preferences_path}")
    with open(path, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    if not isinstance(data, dict):
        raise ValueError("Preferences payload must be a JSON object.")
    if "mandatory_filters" not in data:
        raise ValueError("Preferences payload missing 'mandatory_filters'.")
    return data


def validate_restaurant_schema(df: pd.DataFrame) -> None:
    missing = [col for col in REQUIRED_RESTAURANT_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Restaurant schema missing required columns: {missing}")


def cuisine_match_score(restaurant_cuisine: str, preferred_cuisine: str) -> float:
    if not preferred_cuisine:
        return 0.0
    rc = normalize_text(restaurant_cuisine)
    pc = normalize_text(preferred_cuisine)
    if rc == pc:
        return 1.0
    if pc in rc:
        return 0.8
    return 0.0


def budget_fit_score(cost_for_two: float, budget_min: int, budget_max: int) -> float:
    if pd.isna(cost_for_two):
        return 0.0
    if budget_min == budget_max:
        return 1.0 if cost_for_two == budget_min else 0.0
    midpoint = (budget_min + budget_max) / 2
    max_distance = (budget_max - budget_min) / 2
    distance = abs(cost_for_two - midpoint)
    return max(0.0, 1 - (distance / max_distance))


def optional_bonus_score(row: pd.Series, optional_preferences: Dict) -> float:
    bonus = 0.0
    optional_boolean_keys = ["family_friendly", "quick_service", "outdoor_seating", "veg_only"]

    for key in optional_boolean_keys:
        pref_value = optional_preferences.get(key)
        if pref_value is None or key not in row:
            continue
        if bool(row[key]) == bool(pref_value):
            bonus += 0.05

    return min(bonus, 0.2)


def apply_filters(restaurants: pd.DataFrame, preferences: Dict) -> Tuple[pd.DataFrame, RetrievalReport]:
    report = RetrievalReport(source_rows=len(restaurants))
    mandatory = preferences["mandatory_filters"]

    target_location = normalize_text(mandatory.get("location"))
    budget_range = mandatory.get("budget_range", {})
    budget_min = int(budget_range.get("min_cost_for_two", 0))
    budget_max = int(budget_range.get("max_cost_for_two", 100000))
    target_cuisine = normalize_text(mandatory.get("cuisine"))
    minimum_rating = float(mandatory.get("minimum_rating", 0.0))

    filtered = restaurants.copy()
    filtered["location_normalized"] = filtered["location"].apply(normalize_text)
    filtered["cuisine_normalized"] = filtered["cuisine"].apply(normalize_text)

    filtered = filtered[filtered["location_normalized"] == target_location]
    report.after_location_filter = len(filtered)

    filtered = filtered[
        filtered["cost_for_two"].notna()
        & (filtered["cost_for_two"] >= budget_min)
        & (filtered["cost_for_two"] <= budget_max)
    ]
    report.after_budget_filter = len(filtered)

    filtered = filtered[
        filtered["cuisine_normalized"].apply(
            lambda value: cuisine_match_score(value, target_cuisine) > 0
        )
    ]
    report.after_cuisine_filter = len(filtered)

    filtered = filtered[filtered["rating"].notna() & (filtered["rating"] >= minimum_rating)]
    report.after_rating_filter = len(filtered)

    return filtered, report


def score_and_select_candidates(
    filtered_restaurants: pd.DataFrame, preferences: Dict, top_k: int
) -> pd.DataFrame:
    mandatory = preferences["mandatory_filters"]
    optional_preferences = preferences.get("optional_preferences", {})

    budget_min = int(mandatory["budget_range"]["min_cost_for_two"])
    budget_max = int(mandatory["budget_range"]["max_cost_for_two"])
    preferred_cuisine = mandatory["cuisine"]

    scored = filtered_restaurants.copy()
    scored["rating_component"] = scored["rating"].astype(float).apply(lambda value: (value / 5.0) * 0.5)
    scored["budget_component"] = scored["cost_for_two"].astype(float).apply(
        lambda cost: budget_fit_score(cost, budget_min, budget_max) * 0.3
    )
    scored["cuisine_component"] = scored["cuisine"].apply(
        lambda cuisine: cuisine_match_score(cuisine, preferred_cuisine) * 0.2
    )
    scored["optional_component"] = scored.apply(
        lambda row: optional_bonus_score(row, optional_preferences),
        axis=1,
    )
    scored["rating_component"] = pd.to_numeric(scored["rating_component"], errors="coerce").fillna(0.0)
    scored["budget_component"] = pd.to_numeric(scored["budget_component"], errors="coerce").fillna(0.0)
    scored["cuisine_component"] = pd.to_numeric(scored["cuisine_component"], errors="coerce").fillna(0.0)
    scored["optional_component"] = pd.to_numeric(scored["optional_component"], errors="coerce").fillna(0.0)

    scored["relevance_score"] = (
        scored["rating_component"]
        + scored["budget_component"]
        + scored["cuisine_component"]
        + scored["optional_component"]
    ).round(4)

    scored = scored.sort_values(
        by=["relevance_score", "rating", "cost_for_two"],
        ascending=[False, False, True],
    )
    return scored.head(top_k).reset_index(drop=True)


def run_pipeline(
    restaurant_source: str,
    preferences_source: str,
    output_dir: str,
    top_k: int,
) -> None:
    restaurants = load_restaurants(restaurant_source)
    validate_restaurant_schema(restaurants)
    preferences = load_preferences(preferences_source)

    filtered, report = apply_filters(restaurants, preferences)
    shortlisted = score_and_select_candidates(filtered, preferences, top_k=top_k)
    report.shortlisted_rows = len(shortlisted)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    shortlisted.to_csv(output_path / "candidate_shortlist.csv", index=False)
    shortlisted.to_json(output_path / "candidate_shortlist.json", orient="records", indent=2)
    with open(output_path / "retrieval_report.json", "w", encoding="utf-8") as fp:
        json.dump(report.to_dict(), fp, indent=2)

    print("Phase 3 completed successfully.")
    print(f"Shortlisted rows: {len(shortlisted)}")
    print(f"Output directory: {output_path.resolve()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Phase 3 Candidate Retrieval and Filtering pipeline"
    )
    parser.add_argument(
        "--restaurant-source",
        required=True,
        help="Path to curated restaurants dataset (.csv/.json/.jsonl/.parquet)",
    )
    parser.add_argument(
        "--preferences-source",
        required=True,
        help="Path to Phase 2 preference payload JSON file",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory for candidate shortlist and retrieval report",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=20,
        help="Maximum number of candidates to return",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(
        restaurant_source=args.restaurant_source,
        preferences_source=args.preferences_source,
        output_dir=args.output_dir,
        top_k=args.top_k,
    )
