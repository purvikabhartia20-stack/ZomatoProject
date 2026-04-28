# Phase-Wise Architecture: AI-Powered Restaurant Recommendation System

## Phase 1: Data Foundation

**Goal:** Build a clean and reliable restaurant data layer.

- Ingest dataset from Hugging Face
- Validate schema and handle missing/duplicate values
- Normalize critical fields (location, cuisine, cost ranges, ratings)
- Store processed data in a query-friendly format (CSV/DB)

**Architecture Components:**

- Data loader
- Preprocessing and validation module
- Cleaned restaurant datastore

**Deliverable:** Production-ready curated restaurant dataset.

## Phase 2: User Preference Capture Layer

**Goal:** Create a robust input interface for recommendation requests.

- Build user input form or API endpoint
- Capture mandatory filters (location, budget, cuisine, minimum rating)
- Capture optional preferences (family-friendly, quick service, etc.)
- Validate and standardize input payload

**Architecture Components:**

- Frontend form or request API
- Input validation service
- Preference object builder

**Deliverable:** Structured, validated user preference payload.

## Phase 3: Candidate Retrieval and Filtering

**Goal:** Narrow down restaurants before LLM reasoning.

- Apply deterministic filtering based on user preferences
- Score basic relevance (e.g., rating threshold, budget fit)
- Select top candidate pool for LLM processing

**Architecture Components:**

- Rule-based filter engine
- Lightweight scoring module
- Candidate selector

**Deliverable:** Ranked candidate shortlist for prompt input.

## Phase 4: LLM Orchestration Layer

**Goal:** Convert structured candidates into explainable recommendations.

- Generate prompt from user preferences and candidate restaurants
- Invoke LLM with prompt template and guardrails
- Parse and structure LLM output into machine-readable response

**Architecture Components:**

- Prompt template engine
- LLM connector/service
- Output parser and response normalizer

**Deliverable:** Ranked recommendations with explanations.

## Phase 5: Recommendation Delivery Layer

**Goal:** Present results in a clear and user-friendly way.

- Display top N restaurants with key attributes
- Show AI explanation for each recommendation
- Provide optional summary and alternative suggestions

**Architecture Components:**

- Recommendation response API
- UI renderer (cards/list view)
- Response formatter

**Deliverable:** End-user recommendation view/API response.

## Phase 6: Feedback and Learning Loop

**Goal:** Improve recommendation quality over time.

- Capture implicit feedback (clicks, selections, dwell time)
- Capture explicit feedback (likes/dislikes, ratings)
- Use feedback for prompt refinement and ranking adjustments

**Architecture Components:**

- Feedback collector
- Analytics and logging pipeline
- Prompt/ranking tuning workflow

**Deliverable:** Continuous improvement mechanism for relevance.

## Phase 7: Production Readiness and Monitoring

**Goal:** Ensure reliability, performance, and maintainability.

- Add error handling and fallback responses
- Track latency, recommendation quality, and API success rates
- Enable model and prompt versioning
- Set up deployment pipeline and environment configuration

**Architecture Components:**

- Observability stack (logs, metrics, alerts)
- Versioning and configuration manager
- CI/CD and deployment setup

**Deliverable:** Stable, monitorable production architecture.

## Phase 8: Streamlit Deployment

**Goal:** Package and deploy the full recommendation system as an interactive Streamlit application.

- Build a self-contained Streamlit UI that wraps the end-to-end pipeline
- Expose all user preference inputs (location, budget, cuisine, rating, top N) as Streamlit widgets
- Call the Phase 5 FastAPI backend or run the pipeline inline depending on deployment mode
- Display ranked recommendation cards with AI explanations directly in the Streamlit interface
- Support both local development mode and cloud deployment (Streamlit Community Cloud / HuggingFace Spaces)

**Architecture Components:**

- Streamlit app entry point (`streamlit_app.py`)
- Widget layer for user preference capture
- API client or inline pipeline runner
- Card renderer using `st.container` and `st.columns`
- Environment config for local vs. cloud deployment (`secrets.toml` / `.env`)

**Deployment Targets:**

- Local: `streamlit run streamlit_app.py`
- Streamlit Community Cloud: connect GitHub repo, set `GROQ_API_KEY` in Secrets
- HuggingFace Spaces: Streamlit SDK, add `requirements.txt` and `app.py`

**Deliverable:** Publicly accessible Streamlit app with the full AI recommendation pipeline running end-to-end.

## End-to-End Flow (High Level)

`Dataset -> Preprocessing -> User Input -> Rule-Based Filtering -> LLM Reasoning -> Ranked Recommendations -> UI/API Output -> Feedback Loop -> Streamlit Deployment`
