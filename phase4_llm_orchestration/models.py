from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


def normalize_text(value: str) -> str:
    return " ".join(value.strip().lower().split())


class CandidateRestaurant(BaseModel):
    restaurant_name: str = Field(..., min_length=1, max_length=150)
    location: str = Field(..., min_length=1, max_length=100)
    cuisine: str = Field(..., min_length=1, max_length=120)
    cost_for_two: Optional[int] = Field(default=None, ge=0, le=200000)
    rating: Optional[float] = Field(default=None, ge=0.0, le=5.0)
    relevance_score: Optional[float] = Field(default=None, ge=0.0, le=1.5)

    @field_validator("restaurant_name", "location", "cuisine")
    @classmethod
    def normalize_required_text(cls, value: str) -> str:
        normalized = normalize_text(value)
        if not normalized:
            raise ValueError("field cannot be empty")
        return normalized


class RecommendationRequest(BaseModel):
    preference_payload: Dict[str, Any]
    candidates: List[CandidateRestaurant] = Field(..., min_length=1, max_length=100)
    top_n: int = Field(default=5, ge=1, le=20)

    @field_validator("preference_payload")
    @classmethod
    def validate_preference_payload_shape(cls, value: Dict[str, Any]) -> Dict[str, Any]:
        if "mandatory_filters" not in value:
            raise ValueError("preference_payload must include 'mandatory_filters'.")
        return value


class RecommendationItem(BaseModel):
    rank: int
    restaurant_name: str
    why_recommended: str
    location: str
    cuisine: str
    cost_for_two: Optional[int] = None
    rating: Optional[float] = None
    llm_confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class RecommendationResponse(BaseModel):
    recommendations: List[RecommendationItem]
    summary: str
