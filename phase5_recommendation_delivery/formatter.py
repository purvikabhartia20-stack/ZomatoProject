from typing import List

from models import DisplayCard, DisplayResponse, RecommendationPayload


def format_rating(value: float | None) -> str:
    if value is None:
        return "Rating: N/A"
    return f"Rating: {value:.1f}/5"


def format_cost(value: int | None) -> str:
    if value is None:
        return "Estimated cost for two: N/A"
    return f"Estimated cost for two: INR {value}"


def build_display_response(payload: RecommendationPayload) -> DisplayResponse:
    cards: List[DisplayCard] = []
    for item in payload.recommendations:
        cards.append(
            DisplayCard(
                rank=item.rank,
                restaurant_name=item.restaurant_name,
                cuisine=item.cuisine,
                rating_text=format_rating(item.rating),
                cost_text=format_cost(item.cost_for_two),
                explanation=item.why_recommended,
                location=item.location or "Location unavailable",
            )
        )

    alternatives = [card.restaurant_name for card in cards[3:]]
    summary = payload.summary or "Top recommendations personalized from your preferences."

    return DisplayResponse(
        title="Recommended Restaurants",
        summary=summary,
        cards=cards,
        alternatives=alternatives,
    )
