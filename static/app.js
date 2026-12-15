const state = {
  catalog: null,
  activeView: "home",
  timeframe: "1Y",
  historyItems: [],
  selectedModalItem: null,
};

function setView(viewName) {
  state.activeView = viewName;
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === viewName);
  });
  document.querySelectorAll(".view-section").forEach((sec) => {
    sec.classList.toggle("active", sec.id === `view-${viewName}`);
  });

  if (viewName === "insights") {
    loadInsights(state.timeframe);
  } else if (viewName === "history") {
    loadHistory();
  }
}

function initThemeToggle() {
  const saved = localStorage.getItem("autoinsight-theme") || "light";
  document.documentElement.setAttribute("data-theme", saved);
  const toggleBtn = document.getElementById("theme-toggle");
  toggleBtn.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme") || "light";
    const next = current === "light" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("autoinsight-theme", next);
  });
}

function populateSelect(selectEl, options, selectedValue) {
  selectEl.innerHTML = "";
  options.forEach((opt) => {
    const el = document.createElement("option");
    el.value = opt;
    el.textContent = opt;
    if (String(opt) === String(selectedValue)) {
      el.selected = true;
    }
    selectEl.appendChild(el);
  });
}

function syncModelOptions(preferredModel) {
  if (!state.catalog) return;
  const brand = document.getElementById("input-brand").value;
  const brandInfo = state.catalog.brands[brand];
  const models = brandInfo ? Object.keys(brandInfo.models) : [];
  const modelSelect = document.getElementById("input-model");
  const chosen = preferredModel && models.includes(preferredModel) ? preferredModel : models[0];
  populateSelect(modelSelect, models, chosen);
  applyModelDefaultSpecs();
}

function applyModelDefaultSpecs() {
  if (!state.catalog) return;
  const brand = document.getElementById("input-brand").value;
  const model = document.getElementById("input-model").value;
  const specs = state.catalog.brands[brand]?.models?.[model];
  if (!specs) return;

  document.getElementById("input-body").value = specs.body_type;
  document.getElementById("input-efficiency").value = specs.mileage;
  document.getElementById("input-engine").value = specs.engine;
  document.getElementById("input-seats").value = specs.seats;
}

async function loadCatalog() {
  const res = await fetch("/api/catalog");
  const data = await res.json();
  state.catalog = data;

  const brands = Object.keys(data.brands);
  populateSelect(document.getElementById("input-brand"), brands, "Toyota");

  const years = [];
  for (let y = 2026; y >= 2010; y -= 1) years.push(y);
  populateSelect(document.getElementById("input-year"), years, 2021);

  populateSelect(document.getElementById("input-fuel"), data.fuel_options, "Petrol");
  populateSelect(document.getElementById("input-transmission"), data.transmission_options, "Automatic");
  populateSelect(document.getElementById("input-owner"), data.owner_options, "First Owner");
  populateSelect(document.getElementById("input-body"), data.body_type_options, "Sedan");

  syncModelOptions("Camry");
}

function collectPredictPayload(saveHistory = true) {
  return {
    company: document.getElementById("input-brand").value,
    model: document.getElementById("input-model").value,
    year: Number(document.getElementById("input-year").value),
    fuel_type: document.getElementById("input-fuel").value,
    transmission: document.getElementById("input-transmission").value,
    kms_driven: Number(document.getElementById("input-kms").value),
    owner_type: document.getElementById("input-owner").value,
    body_type: document.getElementById("input-body").value,
    mileage: Number(document.getElementById("input-efficiency").value),
    engine: Number(document.getElementById("input-engine").value),
    seats: Number(document.getElementById("input-seats").value),
    save_history: saveHistory,
  };
}

function markEstimateStale() {
  const badge = document.getElementById("estimate-badge");
  if (!badge) return;
  badge.textContent = "Inputs changed — click Predict Price";
  badge.classList.add("stale");
}

function renderPredictionResult(prediction, badgeText = "Live ML Estimate") {
  const f = prediction.features;
  document.getElementById("result-price").textContent = `₹ ${prediction.price_lakhs.toFixed(2)} Lakh`;
  document.getElementById("result-range").textContent =
    `(Range: ₹ ${prediction.range_low_lakhs.toFixed(1)}L – ₹ ${prediction.range_high_lakhs.toFixed(1)}L)`;
  document.getElementById("result-meta").textContent =
    `${f.company} ${f.model} • ${f.year} • ${f.fuel_type} • ${f.transmission} • ${Number(f.kms_driven).toLocaleString("en-IN")} km`;
  const badge = document.getElementById("estimate-badge");
  if (badge) {
    badge.textContent = badgeText;
    badge.classList.remove("stale");
  }
  const card = document.getElementById("estimate-card");
  if (card) {
    card.classList.remove("updated");
    void card.offsetWidth;
    card.classList.add("updated");
  }
}

async function handlePredictSubmit(event) {
  event.preventDefault();
  const submitBtn = document.getElementById("predict-submit-btn");
  const errorBox = document.getElementById("predict-error");
  errorBox.classList.remove("visible");
  errorBox.textContent = "";

  const payload = collectPredictPayload(true);
  if (!Number.isFinite(payload.kms_driven) || payload.kms_driven < 0) {
    errorBox.textContent = "Please enter a valid non-negative Mileage (km).";
    errorBox.classList.add("visible");
    return;
  }

  submitBtn.disabled = true;
  submitBtn.innerHTML = "<span>⏳</span><span>Calculating Estimate...</span>";

  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok || !data.prediction) {
      throw new Error(data.error || "Unable to compute prediction.");
    }
    renderPredictionResult(data.prediction, "Saved to History");
  } catch (err) {
    errorBox.textContent = err.message || "Prediction failed. Please check your inputs.";
    errorBox.classList.add("visible");
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = "<span>✦</span><span>Predict Price</span>";
  }
}

function renderSparkline(points) {
  const svg = document.getElementById("kpi-sparkline");
  if (!points || points.length < 2) return;
  const w = 96;
  const h = 44;
  const pad = 4;
  const min = Math.min(...points);
  const max = Math.max(...points);
  const span = Math.max(0.1, max - min);

  const coords = points.map((v, i) => {
    const x = pad + (i / (points.length - 1)) * (w - pad * 2);
    const y = h - pad - ((v - min) / span) * (h - pad * 2);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });
  const area = `${pad},${h - pad} ${coords.join(" ")} ${w - pad},${h - pad}`;
  svg.innerHTML = `
    <defs>
      <linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#14b8a6" stop-opacity="0.28"/>
        <stop offset="100%" stop-color="#14b8a6" stop-opacity="0"/>
      </linearGradient>
    </defs>
    <polygon points="${area}" fill="url(#sparkFill)" />
    <polyline points="${coords.join(" ")}" fill="none" stroke="#14b8a6" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
  `;
}

function renderMiniBars(bars) {
  const svg = document.getElementById("kpi-mini-bars");
  if (!bars || !bars.length) return;
  const colors = ["#c7d2fe", "#a5b4fc", "#818cf8", "#6366f1", "#4f46e5"];
  svg.innerHTML = bars
    .map((pct, i) => {
      const h = Math.max(10, Math.round((pct / 100) * 40));
      const x = 6 + i * 16;
      const y = 46 - h;
      return `<rect x="${x}" y="${y}" width="10" height="${h}" rx="3" fill="${colors[i % colors.length]}" />`;
    })
    .join("");
}

function renderTrendChart(series) {
  const container = document.getElementById("trend-chart-container");
  if (!series || series.length < 2) {
    container.innerHTML = "";
    return;
  }

  const width = 560;
  const height = 240;
  const padLeft = 42;
  const padRight = 24;
  const padTop = 34;
  const padBottom = 30;

  const vals = series.map((s) => s.value);
  const minVal = Math.floor(Math.min(...vals) - 2);
  const maxVal = Math.ceil(Math.max(...vals) + 2);
  const span = Math.max(1, maxVal - minVal);
  const plotW = width - padLeft - padRight;
  const plotH = height - padTop - padBottom;

  const points = series.map((pt, idx) => {
    const x = padLeft + (idx / (series.length - 1)) * plotW;
    const y = padTop + (1 - (pt.value - minVal) / span) * plotH;
    return { x, y, label: pt.label, value: pt.value };
  });

  const gridTicks = 3;
  let gridMarkup = "";
  for (let i = 0; i < gridTicks; i += 1) {
    const ratio = i / (gridTicks - 1);
    const val = Math.round(maxVal - ratio * span);
    const y = padTop + ratio * plotH;
    gridMarkup += `
      <line x1="${padLeft}" y1="${y}" x2="${width - padRight}" y2="${y}" stroke="var(--border)" stroke-dasharray="4 4" />
      <text x="${padLeft - 10}" y="${y + 4}" text-anchor="end" font-size="11" fill="var(--text-subtle)">${val}L</text>
    `;
  }

  const lineCoords = points.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  const areaCoords = `${points[0].x.toFixed(1)},${padTop + plotH} ${lineCoords} ${points[points.length - 1].x.toFixed(1)},${padTop + plotH}`;

  const xLabels = points
    .filter((_, idx) => series.length <= 6 || idx % 2 === 0 || idx === series.length - 1)
    .map(
      (p) =>
        `<text x="${p.x.toFixed(1)}" y="${height - 8}" text-anchor="middle" font-size="11" fill="var(--text-subtle)">${p.label}</text>`
    )
    .join("");

  const lastPt = points[points.length - 1];
  const pillW = 64;
  const pillH = 24;
  const pillX = Math.min(width - pillW - 4, Math.max(padLeft, lastPt.x - pillW / 2));
  const pillY = Math.max(2, lastPt.y - 34);

  const dotsMarkup = points
    .map(
      (p, idx) => `
      <circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${idx === points.length - 1 ? 5.5 : 3.5}"
        fill="${idx === points.length - 1 ? "#ffffff" : "#6366f1"}"
        stroke="#6366f1" stroke-width="${idx === points.length - 1 ? 3 : 2}">
        <title>${p.label}: ₹ ${p.value}L</title>
      </circle>
    `
    )
    .join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" width="100%" style="max-height: 245px; display: block;" preserveAspectRatio="xMidYMid meet">
      <defs>
        <linearGradient id="trendAreaGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#7c6cf0" stop-opacity="0.34" />
          <stop offset="100%" stop-color="#7c6cf0" stop-opacity="0.02" />
        </linearGradient>
      </defs>
      ${gridMarkup}
      <polygon points="${areaCoords}" fill="url(#trendAreaGrad)" />
      <polyline points="${lineCoords}" fill="none" stroke="#6366f1" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
      ${dotsMarkup}
      ${xLabels}
      <g>
        <rect x="${pillX.toFixed(1)}" y="${pillY.toFixed(1)}" width="${pillW}" height="${pillH}" rx="7" fill="#1e1b4b" />
        <text x="${(pillX + pillW / 2).toFixed(1)}" y="${(pillY + 16).toFixed(1)}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#ffffff">₹ ${lastPt.value}L</text>
      </g>
    </svg>
  `;
}

function renderBrandDonut(brands) {
  const svg = document.getElementById("brand-donut-svg");
  const legend = document.getElementById("brand-legend");
  const r = 52;
  const c = 2 * Math.PI * r;
  let offset = 0;

  svg.innerHTML = brands
    .map((item) => {
      const segLen = (item.share_pct / 100) * c;
      const arc = `
        <circle
          cx="75" cy="75" r="${r}"
          fill="transparent"
          stroke="${item.color}"
          stroke-width="22"
          stroke-dasharray="${Math.max(0, segLen - 1.5)} ${c}"
          stroke-dashoffset="${-offset}"
          transform="rotate(-90 75 75)"
        />
      `;
      offset += segLen;
      return arc;
    })
    .join("");

  legend.innerHTML = brands
    .map(
      (item) => `
      <li class="brand-legend-item">
        <span class="legend-left">
          <span class="legend-dot" style="background: ${item.color};"></span>
          <span>${item.brand}</span>
        </span>
        <span class="legend-pct">${item.share_pct}%</span>
      </li>
    `
    )
    .join("");
}

async function loadInsights(timeframe) {
  state.timeframe = timeframe;
  document.querySelectorAll(".tf-pill").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.range === timeframe);
  });

  const res = await fetch(`/api/insights?range=${encodeURIComponent(timeframe)}`);
  const data = await res.json();

  document.getElementById("kpi-avg-price").textContent = `₹ ${data.avg_price_lakhs.toFixed(1)} Lakh`;
  document.getElementById("kpi-avg-delta").textContent = `↑ +${data.avg_price_delta_pct}%`;
  document.getElementById("kpi-top-brand").textContent = data.most_popular_brand;
  document.getElementById("kpi-top-share").textContent = `${data.most_popular_share}% market share`;
  document.getElementById("kpi-trend-pct").textContent = `↑ +${data.price_trend_pct}%`;

  renderSparkline(data.sparkline);
  renderMiniBars(data.mini_bars);
  renderTrendChart(data.trend_series);
  renderBrandDonut(data.top_brands);
}

function renderHistoryTable(items) {
  const tbody = document.getElementById("history-tbody");
  if (!items.length) {
    tbody.innerHTML = `
      <tr>
        <td colspan="4" class="empty-state">
          No predictions yet. Go to <strong>Predict</strong> to estimate your first car's value!
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = items
    .map(
      (item) => `
      <tr>
        <td>${item.timestamp_label}</td>
        <td>${item.car_details}</td>
        <td class="history-price">₹ ${Number(item.price_lakhs).toFixed(2)} Lakh</td>
        <td>
          <div class="row-actions">
            <button class="row-action-btn view-entry" data-id="${item.id}" title="View prediction details" aria-label="View prediction details">
              <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" />
                <circle cx="12" cy="12" r="3" />
              </svg>
            </button>
            <button class="row-action-btn delete delete-entry" data-id="${item.id}" title="Delete entry" aria-label="Delete entry">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M3 6h18" />
                <path d="M8 6V4h8v2" />
                <path d="M19 6l-1 14H6L5 6" />
              </svg>
            </button>
          </div>
        </td>
      </tr>
    `
    )
    .join("");

  tbody.querySelectorAll(".view-entry").forEach((btn) => {
    btn.addEventListener("click", () => openHistoryModal(btn.dataset.id));
  });

  tbody.querySelectorAll(".delete-entry").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await fetch(`/api/history/${encodeURIComponent(btn.dataset.id)}`, { method: "DELETE" });
      await loadHistory();
    });
  });
}

async function loadHistory() {
  const res = await fetch("/api/history");
  const data = await res.json();
  state.historyItems = data.items || [];
  renderHistoryTable(state.historyItems);
}

function openHistoryModal(entryId) {
  const item = state.historyItems.find((entry) => entry.id === entryId);
  if (!item) return;
  state.selectedModalItem = item;

  document.getElementById("modal-car-title").textContent = item.car_details;
  document.getElementById("modal-timestamp").textContent = item.timestamp_label;
  document.getElementById("modal-price").textContent = `₹ ${Number(item.price_lakhs).toFixed(2)} Lakh`;
  document.getElementById("modal-range").textContent =
    `(Range: ₹ ${Number(item.range_low_lakhs).toFixed(1)}L – ₹ ${Number(item.range_high_lakhs).toFixed(1)}L)`;

  const f = item.features || {};
  const specs = [
    ["Brand", f.company],
    ["Model", f.model],
    ["Year", f.year],
    ["Fuel Type", f.fuel_type],
    ["Transmission", f.transmission],
    ["Mileage", `${Number(f.kms_driven || 0).toLocaleString("en-IN")} km`],
    ["Body Type", f.body_type],
    ["Owner", f.owner_type],
  ];

  document.getElementById("modal-specs").innerHTML = specs
    .map(
      ([label, val]) => `
      <div class="spec-chip">
        <div class="spec-chip-label">${label}</div>
        <div class="spec-chip-val">${val ?? "—"}</div>
      </div>
    `
    )
    .join("");

  document.getElementById("history-modal").classList.add("open");
}

function closeHistoryModal() {
  document.getElementById("history-modal").classList.remove("open");
}

function loadEntryIntoPredictor(item) {
  if (!item || !item.features) return;
  const f = item.features;
  document.getElementById("input-brand").value = f.company;
  syncModelOptions(f.model);
  document.getElementById("input-year").value = f.year;
  document.getElementById("input-fuel").value = f.fuel_type;
  document.getElementById("input-transmission").value = f.transmission;
  document.getElementById("input-kms").value = f.kms_driven;
  document.getElementById("input-owner").value = f.owner_type || "First Owner";
  document.getElementById("input-body").value = f.body_type || "Sedan";
  document.getElementById("input-efficiency").value = f.mileage || 18.0;
  document.getElementById("input-engine").value = f.engine || 1600;
  document.getElementById("input-seats").value = f.seats || 5;

  renderPredictionResult(
    {
      price_lakhs: item.price_lakhs,
      range_low_lakhs: item.range_low_lakhs,
      range_high_lakhs: item.range_high_lakhs,
      features: f,
    },
    "Loaded from History"
  );

  closeHistoryModal();
  setView("predict");
}

async function bootstrap() {
  initThemeToggle();

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => setView(btn.dataset.view));
  });

  document.getElementById("hero-start-btn").addEventListener("click", () => setView("predict"));

  document.getElementById("input-brand").addEventListener("change", () => {
    syncModelOptions();
    markEstimateStale();
  });
  document.getElementById("input-model").addEventListener("change", () => {
    applyModelDefaultSpecs();
    markEstimateStale();
  });

  ["input-year", "input-fuel", "input-transmission", "input-kms", "input-owner", "input-body", "input-efficiency", "input-engine", "input-seats"].forEach((id) => {
    document.getElementById(id).addEventListener("change", markEstimateStale);
  });

  document.getElementById("toggle-advanced").addEventListener("click", () => {
    const grid = document.getElementById("advanced-grid");
    const arrow = document.getElementById("advanced-arrow");
    const isOpen = grid.classList.toggle("open");
    arrow.textContent = isOpen ? "▾" : "▸";
  });

  document.getElementById("predict-form").addEventListener("submit", handlePredictSubmit);

  document.querySelectorAll(".tf-pill").forEach((btn) => {
    btn.addEventListener("click", () => loadInsights(btn.dataset.range));
  });

  document.getElementById("clear-history-btn").addEventListener("click", async () => {
    await fetch("/api/history", { method: "DELETE" });
    await loadHistory();
  });

  document.getElementById("modal-close-btn").addEventListener("click", closeHistoryModal);
  document.getElementById("history-modal").addEventListener("click", (e) => {
    if (e.target.id === "history-modal") closeHistoryModal();
  });
  document.getElementById("modal-reload-btn").addEventListener("click", () => {
    loadEntryIntoPredictor(state.selectedModalItem);
  });

  await loadCatalog();

  try {
    const previewRes = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(collectPredictPayload(false)),
    });
    if (previewRes.ok) {
      const previewData = await previewRes.json();
      if (previewData.prediction) {
        renderPredictionResult(previewData.prediction, "Live ML Estimate");
      }
    }
  } catch (_) {
    // Non-fatal preview error
  }
}

bootstrap();
