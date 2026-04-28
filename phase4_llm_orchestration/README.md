# Phase 4 Implementation: LLM Orchestration Layer

This folder contains a standalone implementation of **Phase 4** from `docs/phase-wise-architecture.md`.

It handles:

- Prompt generation from user preferences and Phase 3 candidates
- LLM invocation through Groq API
- Parsing and normalization of model output into a stable schema
- Fallback behavior if model output is invalid or out-of-scope

## Files

- `main.py` - FastAPI endpoint for recommendation orchestration
- `prompt_engine.py` - system prompt + dynamic user prompt builder
- `llm_connector.py` - Groq connector implementation
- `parser.py` - output parser and normalizer
- `service.py` - orchestration service layer
- `tests/test_service.py` - unit tests using mock connector
- `.env.example` - environment variable template

## API

### `POST /recommend`

Input:

- `preference_payload` from Phase 2
- `candidates` from Phase 3
- `top_n` recommendation count

Output:

- ranked recommendations with short explanations
- normalized metadata (`location`, `cuisine`, `cost_for_two`, `rating`)
- summary string

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

## Test

```bash
pytest -q
```

## Env

Copy `.env.example` to `.env` and set:

- `GROQ_API_KEY`
- `GROQ_MODEL`

## Deliverable Coverage

This implementation provides the Phase 4 deliverable:
**ranked recommendations with explanations**, ready for Phase 5 UI/API delivery.
