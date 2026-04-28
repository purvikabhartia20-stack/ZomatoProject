from datetime import UTC, datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class ImplicitFeedbackEvent(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=120)
    user_id: Optional[str] = Field(default=None, max_length=120)
    event_type: Literal["impression", "click", "view", "select", "dwell"]
    restaurant_name: str = Field(..., min_length=1, max_length=150)
    dwell_time_seconds: Optional[float] = Field(default=None, ge=0.0, le=36000.0)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ExplicitFeedbackEvent(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=120)
    user_id: Optional[str] = Field(default=None, max_length=120)
    restaurant_name: str = Field(..., min_length=1, max_length=150)
    feedback_type: Literal["like", "dislike", "rating"]
    rating_value: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=300)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class FeedbackAck(BaseModel):
    status: str
    event_id: str


class AnalyticsSummary(BaseModel):
    implicit_events: int
    explicit_events: int
    unique_sessions: int
    clicks: int
    selections: int
    avg_dwell_time_seconds: float
    likes: int
    dislikes: int
    avg_explicit_rating: float
    top_restaurants_by_engagement: list[str]


class TuningRecommendation(BaseModel):
    ranking_adjustments: list[str]
    prompt_adjustments: list[str]
    generated_at: datetime
