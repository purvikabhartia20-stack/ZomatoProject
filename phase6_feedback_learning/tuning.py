from datetime import UTC, datetime

from models import AnalyticsSummary, TuningRecommendation


def build_tuning_recommendation(summary: AnalyticsSummary) -> TuningRecommendation:
    ranking_adjustments: list[str] = []
    prompt_adjustments: list[str] = []

    if summary.selections == 0 and summary.implicit_events > 10:
        ranking_adjustments.append(
            "Increase weight for rating and cuisine-match signals; current shortlist has low selection conversion."
        )
    if summary.avg_dwell_time_seconds < 8 and summary.implicit_events > 0:
        ranking_adjustments.append(
            "Demote low-context results and promote restaurants with richer metadata to improve engagement duration."
        )
    if summary.dislikes > summary.likes:
        prompt_adjustments.append(
            "Update prompt to emphasize stronger reasoning on budget and location fit; add brief trade-off explanation."
        )
    if summary.avg_explicit_rating > 0 and summary.avg_explicit_rating < 3.5:
        prompt_adjustments.append(
            "Require LLM to include confidence and caveat when recommending borderline matches."
        )
    if not ranking_adjustments:
        ranking_adjustments.append(
            "Keep current ranking weights; monitor weekly for drift."
        )
    if not prompt_adjustments:
        prompt_adjustments.append(
            "Keep current prompt; continue collecting feedback for further tuning."
        )

    return TuningRecommendation(
        ranking_adjustments=ranking_adjustments,
        prompt_adjustments=prompt_adjustments,
        generated_at=datetime.now(UTC),
    )
