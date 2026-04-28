from fastapi import FastAPI

from analytics import build_analytics_summary
from models import (
    AnalyticsSummary,
    ExplicitFeedbackEvent,
    FeedbackAck,
    ImplicitFeedbackEvent,
    TuningRecommendation,
)
from storage import FeedbackStorage
from tuning import build_tuning_recommendation


app = FastAPI(
    title="Phase 6 - Feedback and Learning API",
    version="1.0.0",
    description="Captures feedback and generates analytics-driven tuning suggestions.",
)

storage = FeedbackStorage(data_dir="data")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "phase": 6}


@app.post("/feedback/implicit", response_model=FeedbackAck)
def capture_implicit_feedback(event: ImplicitFeedbackEvent) -> FeedbackAck:
    event_id = storage.save_implicit(event.model_dump())
    return FeedbackAck(status="accepted", event_id=event_id)


@app.post("/feedback/explicit", response_model=FeedbackAck)
def capture_explicit_feedback(event: ExplicitFeedbackEvent) -> FeedbackAck:
    event_id = storage.save_explicit(event.model_dump())
    return FeedbackAck(status="accepted", event_id=event_id)


@app.get("/feedback/analytics", response_model=AnalyticsSummary)
def get_feedback_analytics() -> AnalyticsSummary:
    implicit_rows = storage.read_implicit()
    explicit_rows = storage.read_explicit()
    return build_analytics_summary(implicit_rows, explicit_rows)


@app.get("/feedback/tuning", response_model=TuningRecommendation)
def get_tuning_recommendation() -> TuningRecommendation:
    summary = get_feedback_analytics()
    return build_tuning_recommendation(summary)
