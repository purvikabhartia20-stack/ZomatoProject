import json
import logging
import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


LOGGER_NAME = "phase7.api"
logger = logging.getLogger(LOGGER_NAME)

METRICS = {
    "requests_total": 0,
    "requests_failed": 0,
    "recommendations_total": 0,
    "fallback_responses_total": 0,
    "recommendation_latency_ms_sum": 0.0,
}


def setup_logging(log_level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def log_event(event: str, payload: dict) -> None:
    logger.info("%s | %s", event, json.dumps(payload, default=str))


class RequestMetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start = time.perf_counter()
        METRICS["requests_total"] += 1
        try:
            response = await call_next(request)
        except Exception:
            METRICS["requests_failed"] += 1
            raise
        elapsed_ms = (time.perf_counter() - start) * 1000
        METRICS["recommendation_latency_ms_sum"] += elapsed_ms
        response.headers["X-Response-Time-Ms"] = f"{elapsed_ms:.2f}"
        return response


def metrics_snapshot() -> dict:
    requests_total = METRICS["requests_total"]
    avg_latency = (
        METRICS["recommendation_latency_ms_sum"] / requests_total
        if requests_total > 0
        else 0.0
    )
    return {
        **METRICS,
        "recommendation_latency_ms_avg": round(avg_latency, 2),
    }
