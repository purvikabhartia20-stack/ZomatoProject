# Phase 8 – Streamlit Deployment

Self-contained Streamlit app that runs the full recommendation pipeline inline
(no FastAPI server required).

## Run locally

```bash
# From the repo root
pip install -r phase8_streamlit_deployment/requirements.txt
streamlit run phase8_streamlit_deployment/app.py
```

Opens at **http://localhost:8501**

## Environment / API key

The app reads `GROQ_API_KEY` from (in priority order):

1. OS environment variable: `export GROQ_API_KEY=gsk_...`
2. `phase2_user_preference_capture/.env` (already present in this repo)
3. `.streamlit/secrets.toml` when deployed to Streamlit Cloud

## Deploy to Streamlit Community Cloud

1. Push the repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Set **Main file path** to `phase8_streamlit_deployment/app.py`.
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "gsk_..."
   GROQ_MODEL   = "llama-3.1-8b-instant"
   ```
5. Click **Deploy**.

## Deploy to HuggingFace Spaces

1. Create a new Space with **Streamlit** SDK.
2. Upload all files or connect the GitHub repo.
3. Add `GROQ_API_KEY` as a Space secret.
4. The Space entry point is `app.py` (already named correctly).

## Architecture

```
app.py          ← Streamlit UI (widgets, layout, rendering)
pipeline.py     ← Inline Phase 3-4-5 logic (filter → LLM → format)
requirements.txt
.streamlit/
  secrets.toml  ← Cloud secrets template
```

The pipeline reads the curated dataset from:
`../phase1_data_foundation/outputs/restaurants_curated.csv`
