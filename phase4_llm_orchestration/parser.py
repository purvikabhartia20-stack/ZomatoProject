import json
from typing import Dict, List

from models import CandidateRestaurant, RecommendationItem, RecommendationResponse


def _candidate_lookup(candidates: List[CandidateRestaurant]) -> Dict[str, CandidateRestaurant]:
    return {candidate.restaurant_name: candidate for candidate in candidates}


def parse_and_normalize_output(
    llm_raw_output: str,
    candidates: List[CandidateRestaurant],
    top_n: int,
) -> RecommendationResponse:
    parsed = json.loads(llm_raw_output)
    raw_recommendations = parsed.get("recommendations", [])
    summary = parsed.get("summary", "Top recommendations generated from filtered candidates.")

    candidate_map = _candidate_lookup(candidates)
    normalized_items: List[RecommendationItem] = []

    for row in raw_recommendations:
        restaurant_name = str(row.get("restaurant_name", "")).strip().lower()
        if restaurant_name not in candidate_map:
            continue
        candidate = candidate_map[restaurant_name]
        normalized_items.append(
            RecommendationItem(
                rank=len(normalized_items) + 1,
                restaurant_name=candidate.restaurant_name,
                why_recommended=str(row.get("why_recommended", "Good overall fit for your preferences.")),
                location=candidate.location,
                cuisine=candidate.cuisine,
                cost_for_two=candidate.cost_for_two,
                rating=candidate.rating,
                llm_confidence=float(row.get("llm_confidence", 0.5)),
            )
        )
        if len(normalized_items) >= top_n:
            break

    if not normalized_items:
        # Safe fallback: return top candidates without LLM reasoning.
        for candidate in candidates[:top_n]:
            normalized_items.append(
                RecommendationItem(
                    rank=len(normalized_items) + 1,
                    restaurant_name=candidate.restaurant_name,
                    why_recommended="Strong match based on rating, budget, and cuisine filters.",
                    location=candidate.location,
                    cuisine=candidate.cuisine,
                    cost_for_two=candidate.cost_for_two,
                    rating=candidate.rating,
                    llm_confidence=None,
                )
            )
        summary = "Fallback recommendations generated from deterministic shortlist."

    return RecommendationResponse(recommendations=normalized_items, summary=str(summary))
