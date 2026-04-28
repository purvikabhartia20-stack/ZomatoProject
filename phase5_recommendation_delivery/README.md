# Phase 5 Implementation: Recommendation Delivery Layer

This folder contains a standalone implementation of **Phase 5** aligned with `docs/problemstatement.md`.

It handles:

- Recommendation response API for UI consumption
- Response formatter that prepares display-ready cards
- Interactive server-rendered UI with preference form and live results
- Separate Next.js frontend app for the web experience
- Optional alternative suggestions section

## Problem Statement Coverage

The output display includes:

- Restaurant name
- Cuisine
- Rating
- Estimated cost
- AI-generated explanation

## Files

- `main.py` - FastAPI service with API + web UI endpoints
- `formatter.py` - transforms recommendation payload into display cards
- `models.py` - request/response schemas for delivery layer
- `templates/index.html` - card-style recommendation page
- `static/styles.css` - UI styles
- `frontend_nextjs/` - Next.js frontend app
- `tests/test_delivery.py` - API and UI tests

## Endpoints

- `GET /health` - service health check
- `POST /recommendations/display` - returns formatted delivery payload
- `POST /ui/recommendations` - fetches recommendations from curated dataset for UI
- `GET /ui` - renders interactive backend-hosted recommendation page

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

Then open:

- [http://127.0.0.1:8000/ui](http://127.0.0.1:8000/ui)
- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Next.js Frontend

The Next.js app lives in `frontend_nextjs`.

Create `.env.local` from `.env.local.example`, then run:

```bash
cd frontend_nextjs
npm install
npm run dev
```

The frontend calls:

- `NEXT_PUBLIC_API_BASE_URL/ui/recommendations`

## Test

```bash
pytest -q
```

## Deliverable

A clear, user-friendly web experience, with a separate Next.js frontend ready to connect to the recommendation API.
