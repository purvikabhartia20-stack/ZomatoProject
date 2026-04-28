from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


LOCATION_ALIASES = {
    "bengaluru": "bangalore",
    "delhi ncr": "new delhi",
    "ncr": "new delhi",
    "bombay": "mumbai",
    "calcutta": "kolkata",
    "madras": "chennai",
}


CUISINE_ALIASES = {
    "north indian": "north-indian",
    "south indian": "south-indian",
    "street food": "street-food",
    "fast food": "fast-food",
}


def normalize_text(value: str) -> str:
    return " ".join(value.strip().lower().split())


class ServiceSpeed(str, Enum):
    quick = "quick"
    standard = "standard"


class UserPreferenceRequest(BaseModel):
    location: str = Field(..., min_length=2, max_length=100)
    budget_min: int = Field(..., ge=0, le=100000)
    budget_max: int = Field(..., ge=0, le=100000)
    cuisine: str = Field(..., min_length=2, max_length=100)
    minimum_rating: float = Field(..., ge=0.0, le=5.0)

    # Optional preferences for ranking and retrieval.
    family_friendly: Optional[bool] = None
    quick_service: Optional[bool] = None
    service_speed: Optional[ServiceSpeed] = None
    outdoor_seating: Optional[bool] = None
    veg_only: Optional[bool] = None
    preferred_meal_time: Optional[str] = Field(default=None, max_length=30)
    dietary_tags: List[str] = Field(default_factory=list, max_length=10)

    @field_validator("location")
    @classmethod
    def validate_location(cls, value: str) -> str:
        normalized = normalize_text(value)
        if normalized in {"", "-", "n/a", "na", "none", "null"}:
            raise ValueError("location cannot be empty or invalid.")
        return LOCATION_ALIASES.get(normalized, normalized)

    @field_validator("cuisine")
    @classmethod
    def validate_cuisine(cls, value: str) -> str:
        normalized = normalize_text(value)
        if normalized in {"", "-", "n/a", "na", "none", "null"}:
            raise ValueError("cuisine cannot be empty or invalid.")
        return CUISINE_ALIASES.get(normalized, normalized)

    @field_validator("budget_max")
    @classmethod
    def validate_budget_range(cls, budget_max: int, info) -> int:
        budget_min = info.data.get("budget_min")
        if budget_min is not None and budget_max < budget_min:
            raise ValueError("budget_max must be greater than or equal to budget_min.")
        return budget_max

    @field_validator("minimum_rating")
    @classmethod
    def normalize_rating(cls, value: float) -> float:
        return round(value, 2)

    @field_validator("preferred_meal_time")
    @classmethod
    def normalize_meal_time(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = normalize_text(value)
        return normalized or None

    @field_validator("dietary_tags")
    @classmethod
    def normalize_dietary_tags(cls, values: List[str]) -> List[str]:
        normalized_values: List[str] = []
        seen = set()
        for value in values:
            normalized = normalize_text(str(value))
            if not normalized:
                continue
            if normalized not in seen:
                seen.add(normalized)
                normalized_values.append(normalized)
        return normalized_values


class PreferencePayload(BaseModel):
    mandatory_filters: dict
    optional_preferences: dict


def build_preference_payload(request: UserPreferenceRequest) -> PreferencePayload:
    optional_preferences = {
        "family_friendly": request.family_friendly,
        "quick_service": request.quick_service,
        "service_speed": request.service_speed.value if request.service_speed else None,
        "outdoor_seating": request.outdoor_seating,
        "veg_only": request.veg_only,
        "preferred_meal_time": request.preferred_meal_time,
        "dietary_tags": request.dietary_tags,
    }

    return PreferencePayload(
        mandatory_filters={
            "location": request.location,
            "budget_range": {
                "min_cost_for_two": request.budget_min,
                "max_cost_for_two": request.budget_max,
            },
            "cuisine": request.cuisine,
            "minimum_rating": request.minimum_rating,
        },
        optional_preferences={
            key: value
            for key, value in optional_preferences.items()
            if value is not None and value != []
        },
    )
