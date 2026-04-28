import time

import httpx
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from config import load_config
from fallback import deterministic_fallback
from models import RecommendationRequest, RecommendationResponse
from observability import (
    METRICS,
    RequestMetricsMiddleware,
    log_event,
    metrics_snapshot,
    setup_logging,
)


config = load_config()
setup_logging(config.log_level)

app = FastAPI(
    title=config.app_name,
    version="1.0.0",
    description="Production readiness layer with observability, fallback handling, and version metadata.",
)
app.add_middleware(RequestMetricsMiddleware)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "phase": 7,
        "env": config.app_env,
        "prompt_version": config.prompt_version,
        "model_version": config.model_version,
    }


@app.get("/metrics")
def metrics() -> dict:
    return metrics_snapshot()


@app.post("/recommend", response_model=RecommendationResponse)
def recommend(request: RecommendationRequest) -> RecommendationResponse:
    started = time.perf_counter()
    METRICS["recommendations_total"] += 1
    fallback_used = False

    try:
        # Simulate external orchestration call contract (Phase 4 service).
        # In production this can point to real Phase 4 endpoint.
        with httpx.Client(timeout=config.request_timeout_seconds) as client:
            response = client.post(
                "http://127.0.0.1:8001/recommend",
                json=request.model_dump(),
            )
        response.raise_for_status()
        data = response.json()
        recommendations = data.get("recommendations", [])
        summary = data.get("summary", "AI recommendations generated successfully.")
        if not recommendations:
            raise ValueError("Empty recommendations from orchestrator")
    except Exception as exc:
        fallback_used = True
        METRICS["fallback_responses_total"] += 1
        recommendations = [item.model_dump() for item in deterministic_fallback(request.candidates, request.top_n)]
        summary = config.fallback_message
        log_event(
            "recommendation_fallback",
            {"reason": str(exc), "candidate_count": len(request.candidates)},
        )

    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    log_event(
        "recommendation_served",
        {
            "fallback_used": fallback_used,
            "top_n": request.top_n,
            "duration_ms": duration_ms,
        },
    )

    return RecommendationResponse(
        recommendations=recommendations,
        summary=summary,
        fallback_used=fallback_used,
        prompt_version=config.prompt_version,
        model_version=config.model_version,
        metadata={"duration_ms": duration_ms},
    )


@app.exception_handler(Exception)
async def global_exception_handler(_, exc: Exception):
    METRICS["requests_failed"] += 1
    log_event("unhandled_exception", {"error": str(exc)})
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "message": "Unexpected error. Please retry.",
        },
    )
