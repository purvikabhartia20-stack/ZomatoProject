# Phase 2 Implementation: User Preference Capture Layer

This folder contains a standalone implementation of **Phase 2** from `docs/phase-wise-architecture.md`.

It handles:

- User preference capture via API endpoint
- Mandatory filters validation (`location`, `budget`, `cuisine`, `minimum_rating`)
- Optional preferences capture (`family_friendly`, `quick_service`, etc.)
- Input standardization and canonicalization
- Structured preference payload builder

## Files

- `main.py` - FastAPI service with health and preferences endpoints
- `models.py` - request schema, validation logic, and payload builder
- `requirements.txt` - dependencies

## API Endpoints

### `GET /health`

Simple health check endpoint.

### `POST /preferences`

Accepts raw user input and returns a structured, validated preference payload.

Example request:

```json
{
  "location": "Bengaluru",
  "budget_min": 500,
  "budget_max": 1200,
  "cuisine": "North Indian",
  "minimum_rating": 4.1,
  "family_friendly": true,
  "quick_service": true,
  "dietary_tags": ["Jain", "Vegetarian"]
}
```

Example response:

```json
{
  "mandatory_filters": {
    "location": "bangalore",
    "budget_range": {
      "min_cost_for_two": 500,
      "max_cost_for_two": 1200
    },
    "cuisine": "north-indian",
    "minimum_rating": 4.1
  },
  "optional_preferences": {
    "family_friendly": true,
    "quick_service": true,
    "dietary_tags": ["jain", "vegetarian"]
  }
}
```

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

## Deliverable Coverage

This implementation provides the required Phase 2 deliverable:
**structured, validated user preference payload** ready for Phase 3 filtering.
