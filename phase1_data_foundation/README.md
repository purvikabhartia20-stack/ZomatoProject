# Phase 1 Implementation: Data Foundation

This folder contains a standalone implementation of **Phase 1** from `docs/phase-wise-architecture.md`.

It handles:

- Dataset ingestion from local file or URL
- Schema validation (fail-fast for missing required columns)
- Normalization for name/location/cuisine
- Parsing and cleanup for rating and cost
- Deduplication using canonical name + location
- Data quality reporting

## Files

- `pipeline.py` - main runnable pipeline
- `requirements.txt` - dependencies
- `column_mapping.example.json` - optional source-to-standard column mappings

## Standard Output Schema

- `restaurant_name`
- `restaurant_name_canonical`
- `location`
- `cuisine`
- `cost_for_two`
- `rating`

## Edge Cases Covered (from `docs/edge-cases.md`)

- Missing required fields
- Duplicate restaurant records with name variations
- Non-standard ratings (`4.2/5`, `NEW`, `Not rated`)
- Mixed cost formats (`₹800 for two`, numeric strings, missing values)
- Location alias normalization (`Bengaluru` -> `Bangalore`, etc.)
- Schema drift via strict validation and optional column mapping

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python pipeline.py --source "<dataset_path_or_url>" --output-dir "outputs"
```

With optional column mapping:

```bash
python pipeline.py --source "<dataset_path_or_url>" --output-dir "outputs" --column-mapping-file "column_mapping.example.json"
```

## Outputs

The pipeline writes:

- `outputs/restaurants_curated.csv`
- `outputs/restaurants_curated.json`
- `outputs/quality_report.json`

`quality_report.json` includes counts for dropped records, parse failures, and final output volume.
