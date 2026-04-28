from fastapi import FastAPI

from models import PreferencePayload, UserPreferenceRequest, build_preference_payload


app = FastAPI(
    title="Phase 2 - User Preference Capture API",
    version="1.0.0",
    description="Captures, validates, and standardizes recommendation preferences.",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "phase": 2}


@app.post("/preferences", response_model=PreferencePayload)
def capture_preferences(request: UserPreferenceRequest) -> PreferencePayload:
    return build_preference_payload(request)
