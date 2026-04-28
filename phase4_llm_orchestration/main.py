from fastapi import FastAPI, HTTPException

from llm_connector import GroqConnector
from models import RecommendationRequest, RecommendationResponse
from service import RecommendationService


app = FastAPI(
    title="Phase 4 - LLM Orchestration API",
    version="1.0.0",
    description="Generates explainable ranked recommendations from candidate shortlist.",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "phase": 4}


@app.post("/recommend", response_model=RecommendationResponse)
def recommend(request: RecommendationRequest) -> RecommendationResponse:
    service = RecommendationService(connector=GroqConnector())
    try:
        return service.recommend(request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
