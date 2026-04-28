from typing import List, Optional

from pydantic import BaseModel, Field


class RecommendationItem(BaseModel):
    rank: int = Field(..., ge=1)
    restaurant_name: str = Field(..., min_length=1, max_length=150)
    cuisine: str = Field(..., min_length=1, max_length=120)
    rating: Optional[float] = Field(default=None, ge=0.0, le=5.0)
    cost_for_two: Optional[int] = Field(default=None, ge=0)
    why_recommended: str = Field(..., min_length=1, max_length=300)
    location: Optional[str] = Field(default=None, max_length=100)


class RecommendationPayload(BaseModel):
    recommendations: List[RecommendationItem] = Field(..., min_length=1, max_length=20)
    summary: Optional[str] = Field(default=None, max_length=300)


class SearchRequest(BaseModel):
    location: str = Field(..., min_length=2, max_length=100)
    budget_max: int = Field(..., ge=100, le=100000)
    minimum_rating: float = Field(..., ge=0.0, le=5.0)
    cuisine: Optional[str] = Field(default=None, max_length=120)
    top_n: int = Field(default=5, ge=1, le=20)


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
