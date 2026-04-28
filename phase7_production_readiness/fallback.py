from typing import List

from models import RecommendationItem


def deterministic_fallback(candidates: List[dict], top_n: int) -> List[RecommendationItem]:
    ranked = sorted(
        candidates,
        key=lambda row: (
            float(row.get("relevance_score", 0.0)),
            float(row.get("rating", 0.0)),
            -float(row.get("cost_for_two", 10**9)),
        ),
        reverse=True,
    )
    output: List[RecommendationItem] = []
    for idx, row in enumerate(ranked[:top_n], start=1):
        output.append(
            RecommendationItem(
                rank=idx,
                restaurant_name=str(row.get("restaurant_name", "unknown restaurant")),
                cuisine=str(row.get("cuisine", "unknown")),
                rating=float(row["rating"]) if row.get("rating") is not None else None,
                cost_for_two=int(row["cost_for_two"])
                if row.get("cost_for_two") is not None
                else None,
                why_recommended="Fallback ranking based on Phase 3 relevance, rating, and budget-fit signals.",
                location=str(row.get("location", "unknown")),
                source="fallback",
            )
        )
    return output
