import json
from typing import Dict, List

from models import CandidateRestaurant


SYSTEM_PROMPT = (
    "You are a food recommendation assistant. "
    "You must recommend restaurants only from the provided candidate list. "
    "Return strict JSON only, no markdown. "
    "Keep explanations short, factual, and grounded in provided attributes."
)


def build_user_prompt(
    preference_payload: Dict,
    candidates: List[CandidateRestaurant],
    top_n: int,
) -> str:
    candidate_rows = []
    for idx, candidate in enumerate(candidates, start=1):
        candidate_rows.append(
            {
                "candidate_id": idx,
                "restaurant_name": candidate.restaurant_name,
                "location": candidate.location,
                "cuisine": candidate.cuisine,
                "cost_for_two": candidate.cost_for_two,
                "rating": candidate.rating,
                "phase3_relevance_score": candidate.relevance_score,
            }
        )

    schema_hint = {
        "recommendations": [
            {
                "rank": 1,
                "restaurant_name": "string",
                "why_recommended": "short string",
                "llm_confidence": 0.0,
            }
        ],
        "summary": "short string",
    }

    return (
        "User preferences:\n"
        f"{json.dumps(preference_payload, indent=2)}\n\n"
        "Candidate restaurants:\n"
        f"{json.dumps(candidate_rows, indent=2)}\n\n"
        f"Select top {top_n} recommendations.\n"
        "Rules:\n"
        "1) Use only candidate restaurants.\n"
        "2) Return JSON only.\n"
        "3) Keep why_recommended <= 25 words.\n"
        "4) rank should start at 1 and be continuous.\n"
        "5) llm_confidence should be between 0 and 1.\n\n"
        "Expected JSON schema example:\n"
        f"{json.dumps(schema_hint, indent=2)}"
    )
