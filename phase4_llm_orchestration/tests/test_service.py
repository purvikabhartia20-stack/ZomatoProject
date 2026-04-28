import json
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from llm_connector import LLMConnector
from models import RecommendationRequest
from service import RecommendationService


class FakeConnector(LLMConnector):
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps(
            {
                "recommendations": [
                    {
                        "rank": 1,
                        "restaurant_name": "spice house",
                        "why_recommended": "Great rating and budget fit.",
                        "llm_confidence": 0.88,
                    }
                ],
                "summary": "Top recommendation selected from shortlist.",
            }
        )


def test_recommendation_service_returns_normalized_response() -> None:
    request = RecommendationRequest(
        preference_payload={
            "mandatory_filters": {
                "location": "bangalore",
                "budget_range": {"min_cost_for_two": 600, "max_cost_for_two": 1000},
                "cuisine": "north-indian",
                "minimum_rating": 4.0,
            }
        },
        candidates=[
            {
                "restaurant_name": "Spice House",
                "location": "bangalore",
                "cuisine": "north-indian",
                "cost_for_two": 800,
                "rating": 4.5,
                "relevance_score": 0.94,
            }
        ],
        top_n=1,
    )
    service = RecommendationService(connector=FakeConnector())

    response = service.recommend(request)

    assert len(response.recommendations) == 1
    assert response.recommendations[0].restaurant_name == "spice house"
    assert response.recommendations[0].llm_confidence == 0.88
    assert "shortlist" in response.summary.lower()


def test_fallback_when_llm_output_has_unknown_restaurant() -> None:
    class UnknownConnector(LLMConnector):
        def generate(self, system_prompt: str, user_prompt: str) -> str:
            return json.dumps(
                {
                    "recommendations": [
                        {
                            "rank": 1,
                            "restaurant_name": "unknown place",
                            "why_recommended": "Unknown",
                            "llm_confidence": 0.9,
                        }
                    ],
                    "summary": "ignored",
                }
            )

    request = RecommendationRequest(
        preference_payload={"mandatory_filters": {"location": "bangalore"}},
        candidates=[
            {
                "restaurant_name": "Spice House",
                "location": "bangalore",
                "cuisine": "north-indian",
                "cost_for_two": 800,
                "rating": 4.5,
            }
        ],
        top_n=1,
    )
    service = RecommendationService(connector=UnknownConnector())
    response = service.recommend(request)

    assert len(response.recommendations) == 1
    assert response.recommendations[0].restaurant_name == "spice house"
    assert "fallback" in response.summary.lower()
