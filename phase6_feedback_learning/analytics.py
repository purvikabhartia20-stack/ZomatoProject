from collections import Counter
from typing import Dict, List

from models import AnalyticsSummary


def _avg(values: List[float]) -> float:
    if not values:
        return 0.0
    return round(sum(values) / len(values), 2)


def build_analytics_summary(implicit_rows: List[Dict], explicit_rows: List[Dict]) -> AnalyticsSummary:
    sessions = set()
    dwell_values: List[float] = []
    clicks = 0
    selections = 0
    engagement_counter: Counter = Counter()

    for row in implicit_rows:
        session_id = row.get("session_id")
        if session_id:
            sessions.add(session_id)
        event_type = row.get("event_type")
        if event_type == "click":
            clicks += 1
        if event_type == "select":
            selections += 1
        dwell = row.get("dwell_time_seconds")
        if isinstance(dwell, (int, float)):
            dwell_values.append(float(dwell))
        restaurant_name = str(row.get("restaurant_name", "")).strip()
        if restaurant_name:
            engagement_counter[restaurant_name] += 1

    likes = 0
    dislikes = 0
    explicit_ratings: List[float] = []
    for row in explicit_rows:
        session_id = row.get("session_id")
        if session_id:
            sessions.add(session_id)
        feedback_type = row.get("feedback_type")
        if feedback_type == "like":
            likes += 1
        elif feedback_type == "dislike":
            dislikes += 1
        elif feedback_type == "rating":
            rating = row.get("rating_value")
            if isinstance(rating, (int, float)):
                explicit_ratings.append(float(rating))
        restaurant_name = str(row.get("restaurant_name", "")).strip()
        if restaurant_name:
            engagement_counter[restaurant_name] += 1

    top_restaurants = [name for name, _ in engagement_counter.most_common(5)]

    return AnalyticsSummary(
        implicit_events=len(implicit_rows),
        explicit_events=len(explicit_rows),
        unique_sessions=len(sessions),
        clicks=clicks,
        selections=selections,
        avg_dwell_time_seconds=_avg(dwell_values),
        likes=likes,
        dislikes=dislikes,
        avg_explicit_rating=_avg(explicit_ratings),
        top_restaurants_by_engagement=top_restaurants,
    )
