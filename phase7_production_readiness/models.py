from typing import Any, List, Optional

from pydantic import BaseModel, Field


class RecommendationItem(BaseModel):
    rank: int = Field(..., ge=1)
    restaurant_name: str = Field(..., min_length=1, max_length=150)
    cuisine: str = Field(..., min_length=1, max_length=120)
    rating: Optional[float] = Field(default=None, ge=0.0, le=5.0)
    cost_for_two: Optional[int] = Field(default=None, ge=0)
    why_recommended: str = Field(..., min_length=1, max_length=400)
    location: Optional[str] = Field(default=None, max_length=100)
    source: str = Field(default="ai")


class RecommendationRequest(BaseModel):
    preference_payload: dict
    candidates: List[dict] = Field(..., min_length=1, max_length=100)
    top_n: int = Field(default=5, ge=1, le=20)


class RecommendationResponse(BaseModel):
    recommendations: List[RecommendationItem]
    summary: str
    fallback_used: bool
    prompt_version: str
    model_version: str
    metadata: dict[str, Any] = Field(default_factory=dict)
