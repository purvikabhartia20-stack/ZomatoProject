const form = document.getElementById("recommendation-form");
const statusEl = document.getElementById("status");
const summaryEl = document.getElementById("summary");
const cardsEl = document.getElementById("cards");
const alternativesSection = document.getElementById("alternatives");
const alternativesList = document.getElementById("alternatives-list");
const submitBtn = document.getElementById("submit-btn");

function renderCards(cards) {
  cardsEl.innerHTML = "";
  cards.forEach((card) => {
    const article = document.createElement("article");
    article.className = "card";
    article.innerHTML = `
      <div class="card-top">
        <span class="rank">#${card.rank}</span>
        <h2>${card.restaurant_name}</h2>
      </div>
      <p><strong>Cuisine:</strong> ${card.cuisine}</p>
      <p><strong>Location:</strong> ${card.location}</p>
      <p>${card.rating_text}</p>
      <p>${card.cost_text}</p>
      <p class="explanation">${card.explanation}</p>
    `;
    cardsEl.appendChild(article);
  });
}

function renderAlternatives(items) {
  alternativesList.innerHTML = "";
  if (!items || items.length === 0) {
    alternativesSection.classList.add("hidden");
    return;
  }
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    alternativesList.appendChild(li);
  });
  alternativesSection.classList.remove("hidden");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "Fetching recommendations...";
  submitBtn.disabled = true;

  const payload = {
    location: document.getElementById("location").value,
    budget_max: Number(document.getElementById("budget_max").value),
    minimum_rating: Number(document.getElementById("minimum_rating").value),
    cuisine: document.getElementById("cuisine").value || null,
    top_n: Number(document.getElementById("top_n").value),
  };

  try {
    const response = await fetch("/ui/recommendations", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Failed to fetch recommendations.");
    }

    summaryEl.textContent = data.summary;
    renderCards(data.cards);
    renderAlternatives(data.alternatives);
    statusEl.textContent = `Showing ${data.cards.length} recommendations.`;
  } catch (error) {
    summaryEl.textContent = "";
    cardsEl.innerHTML = "";
    renderAlternatives([]);
    statusEl.textContent = error.message || "Something went wrong.";
  } finally {
    submitBtn.disabled = false;
  }
});
