from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend_service import run_recommendation_search
from formatter import build_display_response
from models import DisplayResponse, RecommendationPayload, SearchRequest


app = FastAPI(
    title="Phase 5 - Recommendation Delivery API",
    version="1.0.0",
    description="Formats and renders recommendation output for web UI delivery.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "phase": 5}


@app.post("/recommendations/display", response_model=DisplayResponse)
def format_recommendations(payload: RecommendationPayload) -> DisplayResponse:
    return build_display_response(payload)


@app.get("/ui", response_class=HTMLResponse)
def ui(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )


@app.post("/ui/recommendations", response_model=DisplayResponse)
def ui_recommendations(query: SearchRequest) -> DisplayResponse:
    return run_recommendation_search(query)


@app.post("/api/recommendations", response_model=DisplayResponse)
def api_recommendations(query: SearchRequest) -> DisplayResponse:
    return run_recommendation_search(query)
