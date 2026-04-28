import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd


REQUIRED_COLUMNS = ["restaurant_name", "location"]
OPTIONAL_COLUMNS = ["cuisine", "cost", "rating"]
ALL_EXPECTED_COLUMNS = REQUIRED_COLUMNS + OPTIONAL_COLUMNS


LOCATION_ALIASES = {
    "bengaluru": "bangalore",
    "delhi ncr": "new delhi",
    "ncr": "new delhi",
    "bombay": "mumbai",
    "calcutta": "kolkata",
    "madras": "chennai",
}


@dataclass
class QualityReport:
    source_rows: int = 0
    output_rows: int = 0
    dropped_missing_required: int = 0
    dropped_duplicates: int = 0
    rating_parse_failures: int = 0
    cost_parse_failures: int = 0

    def to_dict(self) -> Dict[str, int]:
        return {
            "source_rows": self.source_rows,
            "output_rows": self.output_rows,
            "dropped_missing_required": self.dropped_missing_required,
            "dropped_duplicates": self.dropped_duplicates,
            "rating_parse_failures": self.rating_parse_failures,
            "cost_parse_failures": self.cost_parse_failures,
        }


def normalize_text(value: object) -> Optional[str]:
    if pd.isna(value):
        return None
    text = str(value).strip().lower()
    text = re.sub(r"\s+", " ", text)
    if text in {"", "-", "n/a", "na", "none", "null"}:
        return None
    return text


def canonical_name(name: object) -> Optional[str]:
    text = normalize_text(name)
    if text is None:
        return None
    # Keep alphanumeric and spaces only for robust dedup keys.
    text = re.sub(r"[^a-z0-9 ]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def canonical_location(location: object) -> Optional[str]:
    text = normalize_text(location)
    if text is None:
        return None
    return LOCATION_ALIASES.get(text, text)


def parse_rating(value: object) -> Optional[float]:
    text = normalize_text(value)
    if text is None:
        return None
    if text in {"new", "not rated"}:
        return None
    match = re.search(r"(\d+(\.\d+)?)", text)
    if not match:
        return None
    rating = float(match.group(1))
    # Ratings must be in expected range.
    if rating < 0 or rating > 5:
        return None
    return round(rating, 2)


def parse_cost_for_two(value: object) -> Optional[int]:
    text = normalize_text(value)
    if text is None:
        return None
    # Extract all digits and keep first integer number.
    match = re.search(r"(\d[\d,]*)", text)
    if not match:
        return None
    digits = match.group(1).replace(",", "")
    try:
        amount = int(digits)
    except ValueError:
        return None
    if amount < 0:
        return None
    return amount


def load_dataset(source: str) -> pd.DataFrame:
    if source.startswith("http://") or source.startswith("https://"):
        if source.endswith(".csv"):
            return pd.read_csv(source)
        if source.endswith(".json") or source.endswith(".jsonl"):
            return pd.read_json(source, lines=source.endswith(".jsonl"))
        if source.endswith(".parquet"):
            return pd.read_parquet(source)
        raise ValueError(
            "Unsupported URL format. Use a .csv, .json/.jsonl, or .parquet URL."
        )

    source_path = Path(source)
    if not source_path.exists():
        raise FileNotFoundError(f"Source file does not exist: {source}")

    if source_path.suffix == ".csv":
        return pd.read_csv(source_path)
    if source_path.suffix in {".json", ".jsonl"}:
        return pd.read_json(source_path, lines=source_path.suffix == ".jsonl")
    if source_path.suffix == ".parquet":
        return pd.read_parquet(source_path)
    raise ValueError("Unsupported file format. Use .csv, .json/.jsonl, or .parquet.")


def rename_columns(df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
    normalized_columns = {col.strip().lower(): col for col in df.columns}
    rename_map = {}
    for source_col, target_col in column_mapping.items():
        source_normalized = source_col.strip().lower()
        if source_normalized in normalized_columns:
            rename_map[normalized_columns[source_normalized]] = target_col
    return df.rename(columns=rename_map)


def validate_schema(df: pd.DataFrame) -> None:
    missing_required = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_required:
        raise ValueError(
            f"Schema validation failed. Missing required columns: {missing_required}"
        )


def build_curated_dataset(df: pd.DataFrame) -> (pd.DataFrame, QualityReport):
    report = QualityReport(source_rows=len(df))

    curated = df.copy()

    for col in ALL_EXPECTED_COLUMNS:
        if col not in curated.columns:
            curated[col] = None

    curated = curated[ALL_EXPECTED_COLUMNS]

    curated["restaurant_name"] = curated["restaurant_name"].apply(normalize_text)
    curated["restaurant_name_canonical"] = curated["restaurant_name"].apply(canonical_name)
    curated["location"] = curated["location"].apply(canonical_location)
    curated["cuisine"] = curated["cuisine"].apply(normalize_text)

    parsed_ratings: List[Optional[float]] = []
    rating_failures = 0
    for value in curated["rating"]:
        parsed = parse_rating(value)
        if parsed is None and normalize_text(value) is not None:
            rating_failures += 1
        parsed_ratings.append(parsed)
    curated["rating"] = parsed_ratings
    report.rating_parse_failures = rating_failures

    parsed_costs: List[Optional[int]] = []
    cost_failures = 0
    for value in curated["cost"]:
        parsed = parse_cost_for_two(value)
        if parsed is None and normalize_text(value) is not None:
            cost_failures += 1
        parsed_costs.append(parsed)
    curated["cost_for_two"] = parsed_costs
    report.cost_parse_failures = cost_failures

    required_before = len(curated)
    curated = curated.dropna(subset=["restaurant_name_canonical", "location"])
    report.dropped_missing_required = required_before - len(curated)

    before_dedup = len(curated)
    curated = curated.drop_duplicates(
        subset=["restaurant_name_canonical", "location"], keep="first"
    )
    report.dropped_duplicates = before_dedup - len(curated)

    curated = curated[
        [
            "restaurant_name",
            "restaurant_name_canonical",
            "location",
            "cuisine",
            "cost_for_two",
            "rating",
        ]
    ].reset_index(drop=True)

    report.output_rows = len(curated)
    return curated, report


def run_pipeline(source: str, output_dir: str, column_mapping: Dict[str, str]) -> None:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    raw_df = load_dataset(source)
    raw_df = rename_columns(raw_df, column_mapping=column_mapping)
    validate_schema(raw_df)

    curated_df, report = build_curated_dataset(raw_df)

    curated_df.to_csv(output_path / "restaurants_curated.csv", index=False)
    curated_df.to_json(output_path / "restaurants_curated.json", orient="records", indent=2)

    with open(output_path / "quality_report.json", "w", encoding="utf-8") as fp:
        json.dump(report.to_dict(), fp, indent=2)

    print("Phase 1 completed successfully.")
    print(f"Curated rows: {report.output_rows}")
    print(f"Output directory: {output_path.resolve()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Phase 1 Data Foundation pipeline")
    parser.add_argument(
        "--source",
        required=True,
        help="Input dataset path or URL (.csv, .json/.jsonl, .parquet)",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory to save curated outputs and quality report",
    )
    parser.add_argument(
        "--column-mapping-file",
        default="",
        help="Optional JSON file mapping source columns to standard columns",
    )
    return parser.parse_args()


def read_column_mapping(mapping_file: str) -> Dict[str, str]:
    if not mapping_file:
        return {}
    path = Path(mapping_file)
    if not path.exists():
        raise FileNotFoundError(f"Column mapping file not found: {mapping_file}")
    with open(path, "r", encoding="utf-8") as fp:
        mapping = json.load(fp)
    if not isinstance(mapping, dict):
        raise ValueError("Column mapping JSON must be an object/dictionary.")
    return {str(k): str(v) for k, v in mapping.items()}


if __name__ == "__main__":
    args = parse_args()
    mappings = read_column_mapping(args.column_mapping_file)
    run_pipeline(args.source, args.output_dir, mappings)
