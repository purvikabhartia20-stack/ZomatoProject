# Phase 3 Implementation: Candidate Retrieval and Filtering

This folder contains a standalone implementation of **Phase 3** from `docs/phase-wise-architecture.md`.

It handles:

- Deterministic filtering using Phase 2 mandatory preferences
- Lightweight relevance scoring for filtered restaurants
- Top-K candidate selection for LLM processing in Phase 4
- Retrieval reporting for debugging and observability

## Files

- `pipeline.py` - filter engine, scoring module, selector, and CLI entrypoint
- `tests/test_pipeline.py` - basic unit tests for filtering and ranking behavior
- `requirements.txt` - dependencies

## Inputs

1. Curated restaurant dataset from Phase 1 (CSV/JSON/JSONL/Parquet), expected columns:
   - `restaurant_name`
   - `restaurant_name_canonical`
   - `location`
   - `cuisine`
   - `cost_for_two`
   - `rating`
2. Preference payload JSON from Phase 2 with:
   - `mandatory_filters`
   - `optional_preferences` (optional in scoring)

## Run

```bash
pip install -r requirements.txt
python pipeline.py --restaurant-source "<path_to_restaurants_curated.csv>" --preferences-source "<path_to_preferences.json>" --output-dir "outputs" --top-k 20
```

## Outputs

- `outputs/candidate_shortlist.csv`
- `outputs/candidate_shortlist.json`
- `outputs/retrieval_report.json`

`retrieval_report.json` includes how many rows remain after each mandatory filter step.

## Deliverable Coverage

This implementation delivers the Phase 3 requirement:
**ranked candidate shortlist for prompt input**.
