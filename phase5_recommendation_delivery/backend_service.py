import json
import os
from pathlib import Path
from typing import Any

import httpx
import pandas as pd
from fastapi import HTTPException

from formatter import build_display_response
from models import DisplayResponse, RecommendationPayload, SearchRequest


CURATED_DATASET = (
    Path(__file__).resolve().parents[1]
    / "phase1_data_foundation"
    / "outputs"
    / "restaurants_curated.csv"
)
PHASE2_ENV_FILE = (
    Path(__file__).resolve().parents[1]
    / "phase2_user_preference_capture"
    / ".env"
)


def _normalize_text(value: object) -> str:
    return " ".join(str(value).strip().lower().split())


def _load_env_file(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def _get_groq_settings() -> tuple[str, str]:
    file_env = _load_env_file(PHASE2_ENV_FILE)
    api_key = os.getenv("GROQ_API_KEY") or file_env.get("GROQ_API_KEY", "")
    model = os.getenv("GROQ_MODEL") or file_env.get("GROQ_MODEL", "llama-3.1-8b-instant")
    return api_key, model


def _load_curated_data() -> pd.DataFrame:
    if not CURATED_DATASET.exists():
        raise HTTPException(
            status_code=500,
            detail=(
                "Curated dataset not found. Run Phase 1 first to generate "
                "'phase1_data_foundation/outputs/restaurants_curated.csv'."
            ),
        )

    df = pd.read_csv(CURATED_DATASET)
    required_columns = {"restaurant_name", "location", "cuisine", "cost_for_two", "rating"}
    if not required_columns.issubset(df.columns):
        raise HTTPException(status_code=500, detail="Curated dataset schema is invalid.")
    return df


def _filter_candidates(query: SearchRequest) -> list[dict[str, Any]]:
    data = _load_curated_data().copy()
    data["location_norm"] = data["location"].apply(_normalize_text)
    data["rating_num"] = pd.to_numeric(data["rating"], errors="coerce")
    data["cost_num"] = pd.to_numeric(data["cost_for_two"], errors="coerce")

    target_location = _normalize_text(query.location)
    target_cuisine = _normalize_text(query.cuisine) if query.cuisine else ""

    filtered = data[data["location_norm"] == target_location]
    filtered = filtered[
        filtered["cost_num"].notna()
        & (filtered["cost_num"] <= query.budget_max)
        & filtered["rating_num"].notna()
        & (filtered["rating_num"] >= query.minimum_rating)
    ]

    if target_cuisine:
        filtered = filtered[
            filtered["cuisine"]
            .fillna("")
            .astype(str)
            .str.lower()
            .str.contains(target_cuisine, na=False)
        ]

    if filtered.empty:
        raise HTTPException(status_code=404, detail="No restaurants matched these filters.")

    filtered = filtered.copy()
    filtered["relevance_score"] = (
        (filtered["rating_num"] / 5.0) * 0.7
        + (1 - (filtered["cost_num"] / max(query.budget_max, 1))) * 0.3
    ).clip(lower=0.0)
    filtered = filtered.sort_values(
        by=["relevance_score", "rating_num", "cost_num"],
        ascending=[False, False, True],
    ).head(max(query.top_n * 4, 12))

    candidates: list[dict[str, Any]] = []
    for row in filtered.itertuples(index=False):
        candidates.append(
            {
                "restaurant_name": str(row.restaurant_name),
                "location": str(row.location),
                "cuisine": str(row.cuisine),
                "cost_for_two": int(row.cost_num),
                "rating": round(float(row.rating_num), 2),
                "relevance_score": round(float(row.relevance_score), 4),
            }
        )
    return candidates


def _build_preference_payload(query: SearchRequest) -> dict[str, Any]:
    return {
        "mandatory_filters": {
            "location": _normalize_text(query.location),
            "budget_range": {
                "min_cost_for_two": 0,
                "max_cost_for_two": query.budget_max,
            },
            "cuisine": _normalize_text(query.cuisine) if query.cuisine else "any",
            "minimum_rating": round(query.minimum_rating, 2),
        },
        "optional_preferences": {},
    }


def _build_prompt(preference_payload: dict[str, Any], candidates: list[dict[str, Any]], top_n: int) -> tuple[str, str]:
    system_prompt = (
        "You are a restaurant recommendation assistant. "
        "Use only the provided candidates. "
        "Return strict JSON with keys 'recommendations' and 'summary'."
    )
    user_prompt = (
        "User preferences:\n"
        f"{json.dumps(preference_payload, indent=2)}\n\n"
        "Candidate restaurants:\n"
        f"{json.dumps(candidates, indent=2)}\n\n"
        f"Select the top {top_n} restaurants.\n"
        "Return JSON only in this shape:\n"
        "{\n"
        '  "recommendations": [\n'
        '    {"restaurant_name": "string", "why_recommended": "short string", "llm_confidence": 0.8}\n'
        "  ],\n"
        '  "summary": "short string"\n'
        "}\n"
    )
    return system_prompt, user_prompt


def _call_groq(system_prompt: str, user_prompt: str) -> str:
    api_key, model = _get_groq_settings()
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing.")

    payload = {
        "model": model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    with httpx.Client(timeout=45) as client:
        response = client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
        )
    response.raise_for_status()
    body = response.json()
    content = body["choices"][0]["message"]["content"]
    return content if isinstance(content, str) else json.dumps(content)


def _normalize_llm_response(
    llm_raw_output: str,
    candidates: list[dict[str, Any]],
    top_n: int,
) -> RecommendationPayload:
    parsed = json.loads(llm_raw_output)
    raw_items = parsed.get("recommendations", [])
    summary = str(parsed.get("summary", "Top recommendations generated from filtered candidates."))
    candidate_map = {item["restaurant_name"].strip().lower(): item for item in candidates}

    recommendations: list[dict[str, Any]] = []
    for row in raw_items:
        restaurant_name = str(row.get("restaurant_name", "")).strip().lower()
        if restaurant_name not in candidate_map:
            continue
        candidate = candidate_map[restaurant_name]
        recommendations.append(
            {
                "rank": len(recommendations) + 1,
                "restaurant_name": candidate["restaurant_name"],
                "cuisine": candidate["cuisine"],
                "rating": candidate["rating"],
                "cost_for_two": candidate["cost_for_two"],
                "why_recommended": str(
                    row.get("why_recommended", "Good overall fit for your preferences.")
                ),
                "location": candidate["location"],
            }
        )
        if len(recommendations) >= top_n:
            break

    if not recommendations:
        return _fallback_payload(candidates, top_n)
    return RecommendationPayload(summary=summary, recommendations=recommendations)


def _fallback_payload(candidates: list[dict[str, Any]], top_n: int) -> RecommendationPayload:
    recommendations: list[dict[str, Any]] = []
    for idx, candidate in enumerate(candidates[:top_n], start=1):
        recommendations.append(
            {
                "rank": idx,
                "restaurant_name": candidate["restaurant_name"],
                "cuisine": candidate["cuisine"],
                "rating": candidate["rating"],
                "cost_for_two": candidate["cost_for_two"],
                "why_recommended": (
                    "Strong match based on location, budget, rating, and shortlist relevance."
                ),
                "location": candidate["location"],
            }
        )
    return RecommendationPayload(
        summary="Fallback recommendations generated from the ranked shortlist.",
        recommendations=recommendations,
    )


def run_recommendation_search(query: SearchRequest) -> DisplayResponse:
    candidates = _filter_candidates(query)
    preference_payload = _build_preference_payload(query)
    try:
        system_prompt, user_prompt = _build_prompt(preference_payload, candidates, query.top_n)
        llm_raw_output = _call_groq(system_prompt, user_prompt)
        payload = _normalize_llm_response(llm_raw_output, candidates, query.top_n)
    except Exception:
        payload = _fallback_payload(candidates, query.top_n)
    return build_display_response(payload)
