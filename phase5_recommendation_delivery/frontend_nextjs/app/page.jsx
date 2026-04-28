"use client";

import { useEffect, useRef, useState, useMemo } from "react";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

// ─── Static data from dataset ────────────────────────────────────────────────

const LOCATIONS = [
  "banashankari","banaswadi","bannerghatta road","basavanagudi","basaveshwara nagar",
  "bellandur","bommanahalli","brigade road","brookefield","btm","central bangalore",
  "church street","city market","commercial street","cunningham road","cv raman nagar",
  "domlur","east bangalore","ejipura","electronic city","frazer town","hbr layout",
  "hebbal","hennur","hosur road","hsr","indiranagar","infantry road",
  "itpl main road, whitefield","jakkur","jalahalli","jayanagar","jeevan bhima nagar",
  "jp nagar","kaggadasapura","kalyan nagar","kammanahalli","kanakapura road","kengeri",
  "koramangala","koramangala 1st block","koramangala 2nd block","koramangala 3rd block",
  "koramangala 4th block","koramangala 5th block","koramangala 6th block",
  "koramangala 7th block","koramangala 8th block","kr puram","kumaraswamy layout",
  "langford town","lavelle road","magadi road","majestic","malleshwaram","marathahalli",
  "mg road","mysore road","nagarbhavi","nagawara","new bel road","north bangalore",
  "old airport road","old madras road","peenya","race course road","rajajinagar",
  "rajarajeshwari nagar","rammurthy nagar","residency road","richmond road","rt nagar",
  "sadashiv nagar","sahakara nagar","sanjay nagar","sankey road","sarjapur road",
  "seshadripuram","shanti nagar","shivajinagar","south bangalore","st. marks road",
  "thippasandra","ulsoor","uttarahalli","varthur main road, whitefield","vasanth nagar",
  "vijay nagar","west bangalore","whitefield","wilson garden","yelahanka","yeshwantpur",
];

const CUISINES = [
  "afghan","afghani","african","american","andhra","arabian","asian","assamese",
  "australian","awadhi","bakery","bar food","bbq","belgian","bengali","beverages",
  "bihari","biryani","bohri","british","bubble tea","burger","burmese","cafe",
  "cantonese","charcoal chicken","chettinad","chinese","coffee","continental",
  "desserts","drinks only","european","fast food","finger food","french","german",
  "goan","greek","grill","gujarati","healthy food","hot dogs","hyderabadi","ice cream",
  "indian","indonesian","iranian","italian","japanese","jewish","juices","kashmiri",
  "kebab","kerala","konkan","korean","lebanese","lucknowi","maharashtrian","malaysian",
  "malwani","mangalorean","mediterranean","mexican","middle eastern","mithai",
  "modern indian","momos","mongolian","mughlai","naga","nepalese","north eastern",
  "north indian","oriya","paan","pan asian","parsi","pizza","portuguese","rajasthani",
  "raw meats","roast chicken","rolls","russian","salad","sandwich","seafood","sindhi",
  "singaporean","south american","south indian","spanish","sri lankan","steak",
  "street food","sushi","tamil","tea","tex-mex","thai","tibetan","turkish","vegan",
  "vietnamese","wraps",
];

// ─── Searchable Dropdown ──────────────────────────────────────────────────────

function SearchableDropdown({ options, value, onChange, placeholder, allowAny = false }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const ref = useRef(null);

  // Close on outside click
  useEffect(() => {
    function handler(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const filtered = useMemo(() => {
    const q = query.toLowerCase();
    return options.filter((o) => o.toLowerCase().includes(q)).slice(0, 50);
  }, [options, query]);

  const displayValue = value
    ? value.split(" ").map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ")
    : "";

  function select(opt) {
    onChange(opt);
    setQuery("");
    setOpen(false);
  }

  function clear(e) {
    e.stopPropagation();
    onChange("");
    setQuery("");
  }

  return (
    <div className="dropdown-wrap" ref={ref}>
      <div
        className={`dropdown-trigger ${open ? "open" : ""}`}
        onClick={() => { setOpen((o) => !o); setQuery(""); }}
      >
        <span className="material-symbols-outlined dropdown-icon">
          {placeholder === "Select location" ? "location_on" : "restaurant"}
        </span>
        <span className={`dropdown-value ${!value ? "placeholder" : ""}`}>
          {displayValue || placeholder}
        </span>
        {value && (
          <span className="material-symbols-outlined dropdown-clear" onClick={clear}>
            close
          </span>
        )}
        <span className="material-symbols-outlined dropdown-chevron">
          {open ? "expand_less" : "expand_more"}
        </span>
      </div>

      {open && (
        <div className="dropdown-panel">
          <div className="dropdown-search-row">
            <span className="material-symbols-outlined" style={{ fontSize: 15, color: "var(--secondary)" }}>search</span>
            <input
              autoFocus
              className="dropdown-search"
              placeholder="Search…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onClick={(e) => e.stopPropagation()}
            />
          </div>
          <ul className="dropdown-list">
            {allowAny && (
              <li
                className={`dropdown-item ${!value ? "active" : ""}`}
                onClick={() => select("")}
              >
                Any cuisine
              </li>
            )}
            {filtered.length === 0 && (
              <li className="dropdown-empty">No results</li>
            )}
            {filtered.map((opt) => (
              <li
                key={opt}
                className={`dropdown-item ${value === opt ? "active" : ""}`}
                onClick={() => select(opt)}
              >
                {opt.split(" ").map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ")}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

// ─── Skeleton ────────────────────────────────────────────────────────────────

function SkeletonCard() {
  return (
    <div className="skeleton-card">
      <div className="skeleton-line" style={{ height: 24, width: "40%" }} />
      <div className="skeleton-line" style={{ height: 14, width: "60%" }} />
      <div className="skeleton-line" style={{ height: 14, width: "80%" }} />
      <div className="skeleton-line" style={{ height: 60, width: "100%", marginTop: 16 }} />
    </div>
  );
}

// ─── Result Card ─────────────────────────────────────────────────────────────

function rankClass(rank) {
  if (rank === 1) return "gold";
  if (rank === 2) return "silver";
  if (rank === 3) return "bronze";
  return "";
}

function ResultCard({ card }) {
  const cuisineTags = card.cuisine
    ? card.cuisine.split(",").map((c) => c.trim()).filter(Boolean)
    : ["Restaurant"];

  return (
    <div className="result-card">
      <div className={`rank-badge ${rankClass(card.rank)}`}>
        {String(card.rank).padStart(2, "0")}
      </div>

      <div className="card-body">
        <div className="card-data">
          <div className="card-name-row">
            <h2 className="card-name">{card.restaurant_name}</h2>
            <div className="card-rating">
              <span className="material-symbols-outlined fill" style={{ color: "var(--primary)", fontSize: 14 }}>star</span>
              {card.rating_text.replace("Rating: ", "").replace("/5", "")}
            </div>
          </div>

          <div className="card-meta">
            <div className="card-meta-item">
              <span className="material-symbols-outlined" style={{ fontSize: 16 }}>location_on</span>
              <span>{card.location}</span>
            </div>
            <div className="card-meta-dot" />
            <div className="card-meta-item">
              <span className="material-symbols-outlined" style={{ fontSize: 16 }}>payments</span>
              <span style={{ color: "var(--on-surface)" }}>
                {card.cost_text.replace("Estimated cost for two: ", "")}
              </span>
            </div>
          </div>

          <div className="card-tags">
            {cuisineTags.map((tag) => (
              <span key={tag} className="card-tag">{tag}</span>
            ))}
          </div>

          <div className="insight-box">
            <span className="insight-label">System Insight</span>
            <p className="insight-text">"{card.explanation}"</p>
          </div>
        </div>

        <div className="card-action">
          <div className="avail-label">Availability Vector</div>
          <div className={`avail-value ${card.rank === 1 ? "high" : "mid"}`}>
            {card.rank === 1 ? "Limited Slots" : "Moderate"}
          </div>
          <button className={`action-btn ${card.rank === 1 ? "primary" : "secondary"}`}>
            <span className="material-symbols-outlined" style={{ fontSize: 16 }}>
              {card.rank === 1 ? "restaurant_menu" : "event_available"}
            </span>
            {card.rank === 1 ? "Reserve Now" : "Check Calendar"}
          </button>
        </div>
      </div>
    </div>
  );
}

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function HomePage() {
  const [location, setLocation]   = useState("bellandur");
  const [cuisine, setCuisine]     = useState("");
  const [budgetMax, setBudgetMax] = useState(2000);
  const [minRating, setMinRating] = useState(4.0);
  const [topN, setTopN]           = useState(5);

  const [loading, setLoading]           = useState(false);
  const [error, setError]               = useState("");
  const [summary, setSummary]           = useState("");
  const [cards, setCards]               = useState([]);
  const [alternatives, setAlternatives] = useState([]);
  const [hasSearched, setHasSearched]   = useState(false);

  const canSubmit = useMemo(() => !!location.trim(), [location]);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!canSubmit || loading) return;

    setLoading(true);
    setError("");
    setSummary("");
    setCards([]);
    setAlternatives([]);
    setHasSearched(true);

    try {
      const res = await fetch(`${API_BASE_URL}/api/recommendations`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          location: location.trim(),
          budget_max: Number(budgetMax),
          minimum_rating: minRating,
          cuisine: cuisine || null,
          top_n: topN,
        }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Request failed.");

      setSummary(data.summary || "");
      setCards(data.cards || []);
      setAlternatives(data.alternatives || []);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">

      {/* ── Top Nav ── */}
      <header className="topnav">
        <div className="topnav-brand">
          <span className="topnav-brand-name">Zomato AI</span>
          <span className="topnav-badge">Beta</span>
        </div>

        {/* Location quick-search in nav */}
        <div className="topnav-search">
          <span className="material-symbols-outlined search-icon">location_on</span>
          <input
            type="text"
            readOnly
            placeholder="Select a location in the sidebar…"
            value={
              location
                ? location.split(" ").map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ")
                : ""
            }
            style={{ cursor: "default" }}
          />
        </div>

        <div className="topnav-actions">
          <button className="icon-btn" aria-label="Notifications">
            <span className="material-symbols-outlined">notifications</span>
            <span className="notif-dot" />
          </button>
          <button className="icon-btn" aria-label="Account">
            <span className="material-symbols-outlined">account_circle</span>
          </button>
        </div>
      </header>

      <div className="body-row">

        {/* ── Sidebar ── */}
        <nav className="sidebar">
          <div className="sidebar-header">
            <p className="sidebar-tagline">
              <span className="material-symbols-outlined fill" style={{ fontSize: 16, color: "var(--primary)", verticalAlign: "middle", marginRight: 6 }}>auto_awesome</span>
              Not sure what to eat? Let us help you find the perfect spot.
            </p>
          </div>

          <form className="sidebar-form" onSubmit={handleSubmit}>
            <div className="sidebar-section-label">
              <span className="dot" />
              Active Parameters
            </div>

            {/* Location dropdown */}
            <div className="form-group">
              <label className="form-label">Location Target</label>
              <SearchableDropdown
                options={LOCATIONS}
                value={location}
                onChange={setLocation}
                placeholder="Select location"
              />
            </div>

            {/* Cuisine dropdown */}
            <div className="form-group">
              <label className="form-label">Cuisine Vector</label>
              <SearchableDropdown
                options={CUISINES}
                value={cuisine}
                onChange={setCuisine}
                placeholder="Any cuisine"
                allowAny
              />
            </div>

            {/* Budget — free number input */}
            <div className="form-group">
              <label className="form-label">
                Budget Tolerance
                <span style={{ color: "var(--secondary)", fontWeight: 400, marginLeft: 4 }}>(₹ for two)</span>
              </label>
              <div className="input-row">
                <span className="material-symbols-outlined" style={{ color: "var(--secondary)", fontSize: 16 }}>payments</span>
                <input
                  type="number"
                  min="100"
                  max="100000"
                  step="100"
                  value={budgetMax}
                  onChange={(e) => setBudgetMax(e.target.value)}
                  placeholder="e.g. 2000"
                />
              </div>
              {/* Quick preset chips */}
              <div className="budget-presets">
                {[500, 1000, 2000, 5000].map((v) => (
                  <button
                    key={v}
                    type="button"
                    className={`preset-chip ${Number(budgetMax) === v ? "active" : ""}`}
                    onClick={() => setBudgetMax(v)}
                  >
                    ₹{v}
                  </button>
                ))}
              </div>
            </div>

            {/* Rating slider */}
            <div className="form-group">
              <label className="form-label">Min. Confidence Score (Rating)</label>
              <input
                type="range"
                className="rating-slider"
                min="0" max="5" step="0.1"
                value={minRating}
                onChange={(e) => setMinRating(parseFloat(e.target.value))}
              />
              <div className="rating-labels">
                <span>0.0</span>
                <span className="active-val">{minRating.toFixed(1)}+</span>
                <span>5.0</span>
              </div>
            </div>

            {/* Top N */}
            <div className="form-group">
              <label className="form-label">Result Count (Top N)</label>
              <div className="input-row">
                <span className="material-symbols-outlined" style={{ color: "var(--secondary)", fontSize: 16 }}>format_list_numbered</span>
                <input
                  type="number"
                  min="1" max="20"
                  value={topN}
                  onChange={(e) => setTopN(Number(e.target.value))}
                />
              </div>
            </div>

            <hr className="sidebar-divider" />

            <button type="submit" className="submit-btn" disabled={loading || !canSubmit}>
              {loading ? (
                <><span className="spinner" /> Analyzing…</>
              ) : (
                <><span className="material-symbols-outlined" style={{ fontSize: 16 }}>auto_awesome</span> Run Analysis</>
              )}
            </button>
          </form>
        </nav>

        {/* ── Main Content ── */}
        <main className="main-content">
          <div className="main-inner">

            {error && (
              <div className="error-banner">
                <span className="material-symbols-outlined" style={{ fontSize: 20 }}>error</span>
                {error}
              </div>
            )}

            {(summary || loading) && (
              <div className="ai-summary">
                <div className="ai-summary-icon">
                  <span className="material-symbols-outlined fill" style={{ color: "var(--primary)", fontSize: 16 }}>auto_awesome</span>
                </div>
                <div>
                  <h1>{loading ? "Analyzing…" : "Analysis Complete"}</h1>
                  <p>
                    {loading
                      ? `Scanning restaurants in ${location.split(" ").map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ")} matching your parameters…`
                      : summary}
                  </p>
                </div>
              </div>
            )}

            {loading && <><SkeletonCard /><SkeletonCard /><SkeletonCard /></>}

            {!loading && !hasSearched && !error && (
              <div className="state-box">
                <span className="material-symbols-outlined state-icon">restaurant_menu</span>
                <h2>Ready to Analyse</h2>
                <p>Set your parameters in the sidebar and hit <strong>Run Analysis</strong> to get AI-ranked restaurant recommendations.</p>
              </div>
            )}

            {!loading && hasSearched && cards.length === 0 && !error && (
              <div className="state-box">
                <span className="material-symbols-outlined state-icon">search_off</span>
                <h2>No Matches Found</h2>
                <p>Try relaxing your filters — lower the minimum rating, increase the budget, or leave cuisine blank.</p>
              </div>
            )}

            {!loading && cards.length > 0 && (
              <div className="result-cards">
                {cards.map((card) => (
                  <ResultCard key={`${card.rank}-${card.restaurant_name}`} card={card} />
                ))}
              </div>
            )}

            {!loading && alternatives.length > 0 && (
              <div className="alternatives-section">
                <div className="alternatives-title">
                  <span className="material-symbols-outlined" style={{ fontSize: 14 }}>more_horiz</span>
                  Also Considered
                </div>
                <div className="alt-chips">
                  {alternatives.map((name) => (
                    <span key={name} className="alt-chip">{name}</span>
                  ))}
                </div>
              </div>
            )}

            {hasSearched && !loading && (
              <div className="main-footer">
                <span className="material-symbols-outlined" style={{ fontSize: 14 }}>terminal</span>
                End of Analysis Output
                <span className="cursor-blink" />
              </div>
            )}

          </div>
        </main>
      </div>
    </div>
  );
}
