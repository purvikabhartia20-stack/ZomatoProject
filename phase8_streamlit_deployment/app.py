"""
Phase 8 – Streamlit Deployment
Run locally:  streamlit run phase8_streamlit_deployment/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make the phase8 folder importable regardless of cwd
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
from pipeline import SearchRequest, run_search

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Zomato AI Recommender",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Dataset-derived options ───────────────────────────────────────────────────

LOCATIONS = [
    "banashankari", "banaswadi", "bannerghatta road", "basavanagudi", "basaveshwara nagar",
    "bellandur", "bommanahalli", "brigade road", "brookefield", "btm", "central bangalore",
    "church street", "city market", "commercial street", "cunningham road", "cv raman nagar",
    "domlur", "east bangalore", "ejipura", "electronic city", "frazer town", "hbr layout",
    "hebbal", "hennur", "hosur road", "hsr", "indiranagar", "infantry road",
    "itpl main road, whitefield", "jakkur", "jalahalli", "jayanagar", "jeevan bhima nagar",
    "jp nagar", "kaggadasapura", "kalyan nagar", "kammanahalli", "kanakapura road", "kengeri",
    "koramangala", "koramangala 1st block", "koramangala 2nd block", "koramangala 3rd block",
    "koramangala 4th block", "koramangala 5th block", "koramangala 6th block",
    "koramangala 7th block", "koramangala 8th block", "kr puram", "kumaraswamy layout",
    "langford town", "lavelle road", "magadi road", "majestic", "malleshwaram", "marathahalli",
    "mg road", "mysore road", "nagarbhavi", "nagawara", "new bel road", "north bangalore",
    "old airport road", "old madras road", "peenya", "race course road", "rajajinagar",
    "rajarajeshwari nagar", "rammurthy nagar", "residency road", "richmond road", "rt nagar",
    "sadashiv nagar", "sahakara nagar", "sanjay nagar", "sankey road", "sarjapur road",
    "seshadripuram", "shanti nagar", "shivajinagar", "south bangalore", "st. marks road",
    "thippasandra", "ulsoor", "uttarahalli", "varthur main road, whitefield", "vasanth nagar",
    "vijay nagar", "west bangalore", "whitefield", "wilson garden", "yelahanka", "yeshwantpur",
]

CUISINES = [
    "Any", "afghan", "american", "andhra", "arabian", "asian", "bakery", "bbq", "bengali",
    "beverages", "biryani", "burger", "cafe", "chettinad", "chinese", "continental",
    "desserts", "european", "fast food", "finger food", "french", "goan", "gujarati",
    "healthy food", "hyderabadi", "ice cream", "italian", "japanese", "juices", "kashmiri",
    "kebab", "kerala", "korean", "lebanese", "maharashtrian", "malaysian", "mangalorean",
    "mediterranean", "mexican", "middle eastern", "mithai", "modern indian", "momos",
    "mughlai", "nepalese", "north indian", "pizza", "rajasthani", "rolls", "salad",
    "sandwich", "seafood", "south indian", "spanish", "steak", "street food", "sushi",
    "thai", "tibetan", "turkish", "vietnamese",
]

# ── Custom CSS ────────────────────────────────────────────────────────────────

st.markdown("""
<style>
/* Dark background */
[data-testid="stAppViewContainer"] { background-color: #131313; }
[data-testid="stSidebar"]          { background-color: #131313; border-right: 1px solid #2a2a2a; }
[data-testid="stHeader"]           { background-color: #131313; border-bottom: 1px solid #2a2a2a; }

/* Typography */
html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif; color: #e5e2e1; }

/* Sidebar tagline */
.tagline { font-size: 13px; color: #e4bebc; line-height: 1.6; margin-bottom: 8px; }

/* Summary banner */
.summary-banner {
    background: #1c1b1b; border: 1px solid #353534; border-left: 3px solid #ffb3b1;
    border-radius: 8px; padding: 16px 20px; margin-bottom: 24px;
    font-size: 14px; color: #e4bebc; line-height: 1.6;
}
.summary-banner strong { color: #e5e2e1; font-size: 16px; display: block; margin-bottom: 6px; }

/* Result card */
.rec-card {
    background: #201f1f; border: 1px solid #2a2a2a; border-radius: 10px;
    padding: 20px 24px; margin-bottom: 16px; position: relative;
    transition: border-color 0.2s;
}
.rec-card:hover { border-color: #5b403f; }

.rank-badge {
    position: absolute; top: 16px; right: 16px;
    width: 40px; height: 40px; border-radius: 6px;
    background: #2a2a2a; display: flex; align-items: center; justify-content: center;
    font-size: 16px; font-weight: 800; color: #e5e2e1;
}
.rank-gold   { color: #fbbf24 !important; }
.rank-silver { color: #c6c6c7 !important; }
.rank-bronze { color: #cd7c54 !important; }

.card-name  { font-size: 20px; font-weight: 700; color: #e5e2e1; margin: 0 48px 4px 0; }
.card-meta  { font-size: 13px; color: #c6c6c7; margin-bottom: 10px; }
.card-tags  { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
.tag        { background: #1c1b1b; border: 1px solid #353534; border-radius: 4px;
              padding: 2px 8px; font-size: 11px; font-weight: 700;
              text-transform: uppercase; letter-spacing: 0.04em; color: #e4bebc; }
.insight    { background: #1c1b1b; border: 1px solid #2a2a2a; border-radius: 6px;
              padding: 12px 16px; font-size: 13px; color: #c6c6c7; font-style: italic;
              line-height: 1.6; }
.insight-lbl { font-size: 10px; font-weight: 700; text-transform: uppercase;
               letter-spacing: 0.08em; color: #ffb3b1; margin-bottom: 6px; }

/* Alternatives */
.alt-section { margin-top: 24px; }
.alt-title   { font-size: 11px; font-weight: 700; text-transform: uppercase;
               letter-spacing: 0.08em; color: #c6c6c7; margin-bottom: 10px; }
.alt-chips   { display: flex; flex-wrap: wrap; gap: 8px; }
.alt-chip    { background: #201f1f; border: 1px solid #2a2a2a; border-radius: 4px;
               padding: 4px 12px; font-size: 12px; font-weight: 600; color: #e4bebc; }

/* Empty / error state */
.state-box  { text-align: center; padding: 80px 24px; color: #c6c6c7; }
.state-icon { font-size: 48px; margin-bottom: 16px; }
.state-title { font-size: 20px; font-weight: 700; color: #e5e2e1; margin-bottom: 8px; }
.state-body  { font-size: 14px; line-height: 1.6; max-width: 360px; margin: 0 auto; }

/* Footer */
.footer { text-align: center; margin-top: 48px; padding-top: 24px;
          border-top: 1px solid #2a2a2a; font-size: 11px; font-weight: 700;
          text-transform: uppercase; letter-spacing: 0.08em; color: #353534; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🍽️ Zomato AI")
    st.markdown(
        '<p class="tagline">✨ Not sure what to eat? Let us help you find the perfect spot.</p>',
        unsafe_allow_html=True,
    )
    st.divider()

    location = st.selectbox(
        "📍 Location",
        options=LOCATIONS,
        index=LOCATIONS.index("bellandur"),
        format_func=lambda x: x.title(),
    )

    cuisine_choice = st.selectbox(
        "🍜 Cuisine",
        options=CUISINES,
        index=0,
        format_func=lambda x: x.title(),
    )
    cuisine = None if cuisine_choice == "Any" else cuisine_choice

    budget_max = st.number_input(
        "💰 Max Budget (₹ for two)",
        min_value=100,
        max_value=100_000,
        value=2000,
        step=100,
        help="Maximum cost for two people",
    )

    min_rating = st.slider(
        "⭐ Minimum Rating",
        min_value=0.0,
        max_value=5.0,
        value=4.0,
        step=0.1,
        format="%.1f",
    )

    top_n = st.number_input(
        "🔢 Number of Results",
        min_value=1,
        max_value=20,
        value=5,
        step=1,
    )

    st.divider()
    run = st.button("✨ Run Analysis", use_container_width=True, type="primary")

# ── Main area ─────────────────────────────────────────────────────────────────

st.markdown("# Zomato AI Recommender")
st.markdown("AI-powered restaurant recommendations for Bangalore, powered by Groq LLM.")

if not run:
    st.markdown("""
    <div class="state-box">
        <div class="state-icon">🍽️</div>
        <div class="state-title">Ready to Analyse</div>
        <div class="state-body">
            Set your preferences in the sidebar and click <strong>Run Analysis</strong>
            to get AI-ranked restaurant recommendations.
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Run pipeline ──────────────────────────────────────────────────────────────

with st.spinner("Scanning restaurants and consulting the AI…"):
    try:
        query  = SearchRequest(
            location=location,
            budget_max=int(budget_max),
            minimum_rating=float(min_rating),
            cuisine=cuisine,
            top_n=int(top_n),
        )
        result = run_search(query)
        error  = None
    except Exception as exc:
        result = None
        error  = str(exc)

# ── Error state ───────────────────────────────────────────────────────────────

if error:
    st.error(f"⚠️ {error}")
    st.stop()

# ── Summary banner ────────────────────────────────────────────────────────────

st.markdown(f"""
<div class="summary-banner">
    <strong>✅ Analysis Complete</strong>
    {result.summary}
</div>
""", unsafe_allow_html=True)

# ── Result cards ──────────────────────────────────────────────────────────────

rank_colors = {1: "rank-gold", 2: "rank-silver", 3: "rank-bronze"}

for card in result.cards:
    rank_cls  = rank_colors.get(card.rank, "")
    tags_html = "".join(
        f'<span class="tag">{t.strip()}</span>'
        for t in card.cuisine.split(",")
        if t.strip()
    )
    st.markdown(f"""
    <div class="rec-card">
        <div class="rank-badge {rank_cls}">{str(card.rank).zfill(2)}</div>
        <div class="card-name">{card.restaurant_name}</div>
        <div class="card-meta">
            📍 {card.location.title()} &nbsp;·&nbsp;
            {card.rating_text} &nbsp;·&nbsp;
            {card.cost_text}
        </div>
        <div class="card-tags">{tags_html}</div>
        <div class="insight">
            <div class="insight-lbl">System Insight</div>
            "{card.explanation}"
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Alternatives ──────────────────────────────────────────────────────────────

if result.alternatives:
    chips = "".join(f'<span class="alt-chip">{name}</span>' for name in result.alternatives)
    st.markdown(f"""
    <div class="alt-section">
        <div class="alt-title">Also Considered</div>
        <div class="alt-chips">{chips}</div>
    </div>
    """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────

st.markdown(
    f'<div class="footer">⬛ End of Analysis · {len(result.cards)} recommendations · Phase 8</div>',
    unsafe_allow_html=True,
)
