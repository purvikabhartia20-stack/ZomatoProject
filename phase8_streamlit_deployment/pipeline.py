"""
Phase 8 – inline pipeline (no FastAPI dependency).
Replicates the Phase 3-4-5 logic so the Streamlit app is fully self-contained.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import httpx
import pandas as pd
from pydantic import BaseModel, Field
from typing import List, Optional


# ── Models ────────────────────────────────────────────────────────────────────

class SearchRequest(BaseModel):
    location: str = Field(..., min_length=2, max_length=100)
    budget_max: int = Field(..., ge=100, le=100_000)
    minimum_rating: float = Field(..., ge=0.0, le=5.0)
    cuisine: Optional[str] = Field(default=None, max_length=120)
    top_n: int = Field(default=5, ge=1, le=20)


class RecommendationItem(BaseModel):
    rank: int
    restaurant_name: str
    cuisine: str
    rating: Optional[float]
    cost_for_two: Optional[int]
    why_recommended: str
    location: Optional[str]


class DisplayCard(BaseModel):
    rank: int
    restaurant_name: str
    cuisine: str
    rating_text: str
    cost_text: str
    explanation: str
    location: str


class DisplayResponse(BaseModel):
    title: str
    summary: str
    cards: List[DisplayCard]
    alternatives: List[str]


# ── Paths ─────────────────────────────────────────────────────────────────────

_ROOT = Path(__file__).resolve().parents[1]
CURATED_DATASET = _ROOT / "phase1_data_foundation" / "outputs" / "restaurants_curated.csv"
_ENV_FILE = _ROOT / "phase2_user_preference_capture" / ".env"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _norm(value: object) -> str:
    return " ".join(str(value).strip().lower().split())


def _load_env() -> dict[str, str]:
    if not _ENV_FILE.exists():
        return {}
    out: dict[str, str] = {}
    for line in _ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def _groq_settings() -> tuple[str, str]:
    env = _load_env()
    key = os.getenv("GROQ_API_KEY") or env.get("GROQ_API_KEY", "")
    model = os.getenv("GROQ_MODEL") or env.get("GROQ_MODEL", "llama-3.1-8b-instant")
    return key, model


# ── Phase 3: Candidate filtering ─────────────────────────────────────────────

def filter_candidates(query: SearchRequest) -> list[dict[str, Any]]:
    if not CURATED_DATASET.exists():
        raise FileNotFoundError(
            "Curated dataset not found. Run Phase 1 first:\n"
            "  python phase1_data_foundation/pipeline.py --source <url> --output-dir phase1_data_foundation/outputs"
        )

    df = pd.read_csv(CURATED_DATASET).copy()
    df["location_norm"] = df["location"].apply(_norm)
    df["rating_num"]    = pd.to_numeric(df["rating"],       errors="coerce")
    df["cost_num"]      = pd.to_numeric(df["cost_for_two"], errors="coerce")

    target_loc     = _norm(query.location)
    target_cuisine = _norm(query.cuisine) if query.cuisine else ""

    filtered = df[df["location_norm"] == target_loc]
    filtered = filtered[
        filtered["cost_num"].notna()
        & (filtered["cost_num"] <= query.budget_max)
        & filtered["rating_num"].notna()
        & (filtered["rating_num"] >= query.minimum_rating)
    ]

    if target_cuisine:
        filtered = filtered[
            filtered["cuisine"].fillna("").astype(str).str.lower()
            .str.contains(target_cuisine, na=False)
        ]

    if filtered.empty:
        return []

    filtered = filtered.copy()
    filtered["relevance_score"] = (
        (filtered["rating_num"] / 5.0) * 0.7
        + (1 - (filtered["cost_num"] / max(query.budget_max, 1))) * 0.3
    ).clip(lower=0.0)

    filtered = filtered.sort_values(
        ["relevance_score", "rating_num", "cost_num"],
        ascending=[False, False, True],
    ).head(max(query.top_n * 4, 12))

    return [
        {
            "restaurant_name": str(row.restaurant_name),
            "location":        str(row.location),
            "cuisine":         str(row.cuisine),
            "cost_for_two":    int(row.cost_num),
            "rating":          round(float(row.rating_num), 2),
            "relevance_score": round(float(row.relevance_score), 4),
        }
        for row in filtered.itertuples(index=False)
    ]


# ── Phase 4: LLM orchestration ────────────────────────────────────────────────

def _build_prompt(query: SearchRequest, candidates: list[dict]) -> tuple[str, str]:
    preference_payload = {
        "mandatory_filters": {
            "location":       _norm(query.location),
            "budget_range":   {"min_cost_for_two": 0, "max_cost_for_two": query.budget_max},
            "cuisine":        _norm(query.cuisine) if query.cuisine else "any",
            "minimum_rating": round(query.minimum_rating, 2),
        },
        "optional_preferences": {},
    }
    system = (
        "You are a restaurant recommendation assistant. "
        "Use only the provided candidates. "
        "Return strict JSON with keys 'recommendations' and 'summary'."
    )
    user = (
        f"User preferences:\n{json.dumps(preference_payload, indent=2)}\n\n"
        f"Candidate restaurants:\n{json.dumps(candidates, indent=2)}\n\n"
        f"Select the top {query.top_n} restaurants.\n"
        "Return JSON only in this shape:\n"
        "{\n"
        '  "recommendations": [\n'
        '    {"restaurant_name": "string", "why_recommended": "short string", "llm_confidence": 0.8}\n'
        "  ],\n"
        '  "summary": "short string"\n'
        "}\n"
    )
    return system, user


def _call_groq(system: str, user: str) -> str:
    api_key, model = _groq_settings()
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set.")

    with httpx.Client(timeout=45) as client:
        resp = client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "temperature": 0.2,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user",   "content": user},
                ],
            },
        )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    return content if isinstance(content, str) else json.dumps(content)


def _parse_llm(raw: str, candidates: list[dict], top_n: int) -> tuple[list[RecommendationItem], str]:
    parsed   = json.loads(raw)
    items    = parsed.get("recommendations", [])
    summary  = str(parsed.get("summary", "Top recommendations generated from filtered candidates."))
    cand_map = {c["restaurant_name"].strip().lower(): c for c in candidates}

    recs: list[RecommendationItem] = []
    for row in items:
        name = str(row.get("restaurant_name", "")).strip().lower()
        if name not in cand_map:
            continue
        c = cand_map[name]
        recs.append(RecommendationItem(
            rank=len(recs) + 1,
            restaurant_name=c["restaurant_name"],
            cuisine=c["cuisine"],
            rating=c["rating"],
            cost_for_two=c["cost_for_two"],
            why_recommended=str(row.get("why_recommended", "Good overall fit.")),
            location=c["location"],
        ))
        if len(recs) >= top_n:
            break

    return recs, summary


def _fallback(candidates: list[dict], top_n: int) -> tuple[list[RecommendationItem], str]:
    recs = [
        RecommendationItem(
            rank=i + 1,
            restaurant_name=c["restaurant_name"],
            cuisine=c["cuisine"],
            rating=c["rating"],
            cost_for_two=c["cost_for_two"],
            why_recommended="Strong match based on location, budget, rating, and relevance score.",
            location=c["location"],
        )
        for i, c in enumerate(candidates[:top_n])
    ]
    return recs, "Fallback recommendations generated from the ranked shortlist."


# ── Phase 5: Formatter ────────────────────────────────────────────────────────

def _to_display(recs: list[RecommendationItem], summary: str) -> DisplayResponse:
    cards = [
        DisplayCard(
            rank=r.rank,
            restaurant_name=r.restaurant_name,
            cuisine=r.cuisine,
            rating_text=f"Rating: {r.rating:.1f}/5" if r.rating is not None else "Rating: N/A",
            cost_text=f"₹{r.cost_for_two} for two" if r.cost_for_two is not None else "Cost: N/A",
            explanation=r.why_recommended,
            location=r.location or "Location unavailable",
        )
        for r in recs
    ]
    return DisplayResponse(
        title="Recommended Restaurants",
        summary=summary,
        cards=cards,
        alternatives=[c.restaurant_name for c in cards[3:]],
    )


# ── Public entry point ────────────────────────────────────────────────────────

def run_search(query: SearchRequest) -> DisplayResponse:
    """Full pipeline: filter → LLM rank → format. Falls back gracefully."""
    candidates = filter_candidates(query)
    if not candidates:
        raise ValueError("No restaurants matched your filters. Try relaxing budget, rating, or cuisine.")

    try:
        system, user = _build_prompt(query, candidates)
        raw          = _call_groq(system, user)
        recs, summary = _parse_llm(raw, candidates, query.top_n)
        if not recs:
            raise ValueError("LLM returned no usable results.")
    except Exception:
        recs, summary = _fallback(candidates, query.top_n)

    return _to_display(recs, summary)
