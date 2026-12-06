"use strict";

(() => {
  const form = document.getElementById("prediction-form");
  const submitBtn = document.getElementById("submit-btn");
  const statusRegion = document.getElementById("status-announcer");
  const resultEmpty = document.getElementById("result-empty");
  const resultContent = document.getElementById("result-content");
  const serverErrorBox = document.getElementById("server-error-box");

  const predOffenceEl = document.getElementById("pred-offence");
  const predConfidenceEl = document.getElementById("pred-confidence");
  const groundTruthEl = document.getElementById("ground-truth-banner");
  const top3El = document.getElementById("top3-cards");
  const probTbodyEl = document.getElementById("prob-tbody");
  const postmanPreEl = document.getElementById("postman-json-pre");
  const copyJsonBtn = document.getElementById("copy-json-btn");

  const loadRandomBtn = document.getElementById("load-random-test-btn");
  const loadByOffenceBtn = document.getElementById("load-by-offence-btn");
  const testOffenceSelect = document.getElementById("test-offence-filter");
  const fillCoordsBtn = document.getElementById("fill-coords-btn");

  const locationSelect = document.getElementById("LOCATION_TYPE");
  const premisesSelect = document.getElementById("PREMISES_TYPE");
  const hoodInput = document.getElementById("NEIGHBOURHOOD_158");
  const divisionSelect = document.getElementById("DIVISION");
  const latInput = document.getElementById("LAT_WGS84");
  const lonInput = document.getElementById("LONG_WGS84");

  let metadataCache = null;
  let currentGroundTruth = null;

  // ------------------------------------------------------------
  // 1. Accessible ARIA validation sync (only after interaction)
  // ------------------------------------------------------------
  const announcer = document.createElement("div");
  announcer.setAttribute("aria-live", "polite");
  announcer.classList.add("visually-hidden");
  document.body.append(announcer);
  let announceTimer = null;

  const flagged = new WeakSet();
  const announced = new WeakSet();

  const linkError = (el, shown) => {
    const errorId = el.dataset.error;
    if (!errorId) return;
    const ids = (el.getAttribute("aria-describedby") || "")
      .split(/\s+/)
      .filter((id) => id && id !== errorId);
    if (shown) ids.push(errorId);
    if (ids.length) el.setAttribute("aria-describedby", ids.join(" "));
    else el.removeAttribute("aria-describedby");
  };

  const announceError = (el) => {
    const errEl = document.getElementById(el.dataset.error);
    if (!errEl) return;
    const labelText = el.labels?.[0]?.textContent?.replace("*", "").trim() || el.name;
    clearTimeout(announceTimer);
    announcer.textContent = "";
    announceTimer = setTimeout(() => {
      announcer.textContent = `${labelText}: ${errEl.textContent.trim()}`;
    }, 350);
  };

  const supportsUserInvalid = CSS.supports("selector(:user-invalid)");
  const dirtyState = new WeakMap();

  const syncControl = (el, shouldAnnounce = false) => {
    if (!el.matches?.("input, select, textarea")) return;
    let isInvalid = false;

    if (supportsUserInvalid) {
      isInvalid = el.matches(":user-invalid");
    } else {
      const state = dirtyState.get(el);
      if (state?.hasInteracted && state?.hasBlurred) {
        isInvalid = !el.validity.valid;
        el.classList.toggle("user-invalid-fallback", isInvalid);
        el.classList.toggle("user-valid-fallback", !isInvalid);
      }
    }

    if (isInvalid) {
      if (shouldAnnounce && !announced.has(el)) {
        announceError(el);
        announced.add(el);
      }
      el.setAttribute("aria-invalid", "true");
      linkError(el, true);
      flagged.add(el);
    } else if (flagged.has(el) || el.getAttribute("aria-invalid") !== "true") {
      el.setAttribute("aria-invalid", "false");
      linkError(el, false);
      flagged.delete(el);
      announced.delete(el);
    }
  };

  form.querySelectorAll("input, select").forEach((el) => {
    el.setAttribute("aria-invalid", "false");
  });

  form.addEventListener("blur", (e) => {
    const state = dirtyState.get(e.target) || { hasInteracted: false, hasBlurred: false };
    state.hasBlurred = true;
    dirtyState.set(e.target, state);
    syncControl(e.target, true);
  }, true);

  form.addEventListener("input", (e) => {
    const state = dirtyState.get(e.target) || { hasInteracted: false, hasBlurred: false };
    state.hasInteracted = true;
    dirtyState.set(e.target, state);
    if (e.target.hasAttribute("aria-invalid")) syncControl(e.target, false);
    updatePostmanPreview();
  });

  form.addEventListener("change", (e) => {
    const state = dirtyState.get(e.target) || { hasInteracted: false, hasBlurred: true };
    state.hasInteracted = true;
    state.hasBlurred = true;
    dirtyState.set(e.target, state);
    syncControl(e.target, true);
    updatePostmanPreview();
  }, true);

  form.addEventListener("invalid", (e) => {
    const state = dirtyState.get(e.target) || { hasInteracted: true, hasBlurred: true };
    state.hasInteracted = true;
    state.hasBlurred = true;
    dirtyState.set(e.target, state);
    announced.add(e.target);
    syncControl(e.target, false);
  }, true);

  form.addEventListener("reset", () => {
    currentGroundTruth = null;
    if (groundTruthEl) groundTruthEl.hidden = true;
    hideServerError();
    setTimeout(() => {
      form.querySelectorAll("input, select").forEach((el) => {
        dirtyState.delete(el);
        el.classList.remove("user-invalid-fallback", "user-valid-fallback");
        syncControl(el, false);
      });
      updatePostmanPreview();
    }, 0);
  });

  // ------------------------------------------------------------
  // 2. Metadata & Smart Helpers (Premises / Centroid Sync)
  // ------------------------------------------------------------
  async function ensureMetadata() {
    if (metadataCache) return metadataCache;
    const res = await fetch("/api/metadata");
    if (!res.ok) throw new Error("Failed to load metadata");
    metadataCache = await res.json();
    return metadataCache;
  }

  locationSelect.addEventListener("change", async () => {
    try {
      const meta = await ensureMetadata();
      const suggestedPremises = meta.location_to_premises?.[locationSelect.value];
      if (suggestedPremises && [...premisesSelect.options].some((o) => o.value === suggestedPremises)) {
        premisesSelect.value = suggestedPremises;
      }
      updatePostmanPreview();
    } catch {
      // Non-fatal helper
    }
  });

  fillCoordsBtn.addEventListener("click", async () => {
    try {
      const meta = await ensureMetadata();
      const hood = hoodInput.value.trim();
      const centroid = meta.neighbourhood_centroids?.[hood];
      if (centroid) {
        latInput.value = centroid.LAT_WGS84;
        lonInput.value = centroid.LONG_WGS84;
        const suggestedDiv = meta.neighbourhood_to_division?.[hood];
        if (suggestedDiv && [...divisionSelect.options].some((o) => o.value === suggestedDiv)) {
          divisionSelect.value = suggestedDiv;
        }
        statusRegion.textContent = `Updated coordinates and division for ${hood}.`;
      } else {
        statusRegion.textContent = `No centroid found for "${hood}". Please choose a neighbourhood from the list.`;
      }
      updatePostmanPreview();
    } catch {
      statusRegion.textContent = "Could not fetch neighbourhood coordinates.";
    }
  });

  // ------------------------------------------------------------
  // 3. Payload Builder & Postman JSON Preview
  // ------------------------------------------------------------
  function getFormPayload() {
    const fd = new FormData(form);
    return {
      OCC_YEAR: Number(fd.get("OCC_YEAR")),
      OCC_MONTH: String(fd.get("OCC_MONTH") || "").trim(),
      OCC_DAY: Number(fd.get("OCC_DAY")),
      OCC_DOW: String(fd.get("OCC_DOW") || "").trim(),
      OCC_HOUR: Number(fd.get("OCC_HOUR")),
      DIVISION: String(fd.get("DIVISION") || "").trim(),
      PREMISES_TYPE: String(fd.get("PREMISES_TYPE") || "").trim(),
      LOCATION_TYPE: String(fd.get("LOCATION_TYPE") || "").trim(),
      NEIGHBOURHOOD_158: String(fd.get("NEIGHBOURHOOD_158") || "").trim(),
      LAT_WGS84: Number(fd.get("LAT_WGS84")),
      LONG_WGS84: Number(fd.get("LONG_WGS84")),
    };
  }

  function updatePostmanPreview() {
    if (!postmanPreEl) return;
    postmanPreEl.textContent = JSON.stringify(getFormPayload(), null, 2);
  }

  function populateForm(record) {
    Object.entries(record).forEach(([key, value]) => {
      const el = form.elements.namedItem(key);
      if (el) {
        el.value = value;
      }
    });
    updatePostmanPreview();
  }

  function showServerError(messages) {
    serverErrorBox.hidden = false;
    serverErrorBox.replaceChildren();
    const title = document.createElement("strong");
    title.textContent = "Please fix the following input issues:";
    const ul = document.createElement("ul");
    messages.forEach((msg) => {
      const li = document.createElement("li");
      li.textContent = msg;
      ul.appendChild(li);
    });
    serverErrorBox.append(title, ul);
  }

  function hideServerError() {
    serverErrorBox.hidden = true;
    serverErrorBox.replaceChildren();
  }

  // ------------------------------------------------------------
  // 4. Render Prediction Results Safely (No innerHTML XSS)
  // ------------------------------------------------------------
  function renderPrediction(data) {
    hideServerError();
    resultEmpty.hidden = true;
    resultContent.hidden = false;

    predOffenceEl.textContent = data.predicted_offence;
    predConfidenceEl.textContent = `Top confidence: ${data.confidence_pct.toFixed(2)}% · Model: ${data.model_name}`;

    if (currentGroundTruth) {
      groundTruthEl.hidden = false;
      groundTruthEl.classList.remove("is-match", "is-top3");
      const inTop3 = data.top_3_predictions.some((p) => p.offence === currentGroundTruth.actual_offence);
      const isExact = data.predicted_offence === currentGroundTruth.actual_offence;

      let verdict = "Outside Top-3";
      if (isExact) {
        verdict = "Exact Match!";
        groundTruthEl.classList.add("is-match");
      } else if (inTop3) {
        verdict = "In Top-3 Risks";
        groundTruthEl.classList.add("is-top3");
      }

      groundTruthEl.textContent =
        `Unseen Test Case #${currentGroundTruth.test_index} — Actual Offence: ` +
        `${currentGroundTruth.actual_offence} (${verdict})`;
    } else {
      groundTruthEl.hidden = true;
    }

    // Top-3 cards
    top3El.replaceChildren();
    data.top_3_predictions.forEach((item, idx) => {
      const card = document.createElement("div");
      card.className = "top3-card";

      const rank = document.createElement("div");
      rank.className = "top3-rank";
      rank.textContent = `#${idx + 1} Likelihood`;

      const name = document.createElement("div");
      name.className = "top3-name";
      name.textContent = item.offence;

      const pct = document.createElement("div");
      pct.className = "top3-pct";
      pct.textContent = `${item.confidence_pct.toFixed(2)}%`;

      card.append(rank, name, pct);
      top3El.appendChild(card);
    });

    // Full 9-class probability table
    probTbodyEl.replaceChildren();
    data.all_probabilities.forEach((item, idx) => {
      const tr = document.createElement("tr");

      const th = document.createElement("th");
      th.scope = "row";
      th.textContent = item.offence;

      const tdRank = document.createElement("td");
      tdRank.textContent = String(idx + 1);

      const tdBar = document.createElement("td");
      const track = document.createElement("div");
      track.className = "prob-bar-track";
      const fill = document.createElement("div");
      fill.className = "prob-bar-fill";
      fill.style.width = `${Math.max(item.confidence_pct, 1)}%`;
      track.appendChild(fill);
      tdBar.appendChild(track);

      const tdPct = document.createElement("td");
      tdPct.textContent = `${item.confidence_pct.toFixed(2)}%`;

      tr.append(th, tdRank, tdBar, tdPct);
      probTbodyEl.appendChild(tr);
    });

    statusRegion.textContent = `Prediction updated: ${data.predicted_offence} (${data.confidence_pct.toFixed(1)}% confidence).`;
  }

  // ------------------------------------------------------------
  // 5. Submit Form via Fetch API (/predict)
  // ------------------------------------------------------------
  async function runPrediction(payload) {
    submitBtn.disabled = true;
    submitBtn.textContent = "Predicting...";
    try {
      const res = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        const msgs = Array.isArray(data.details) ? data.details : [data.error || "Prediction failed."];
        showServerError(msgs);
        return;
      }
      renderPrediction(data);
    } catch {
      showServerError(["Network error calling /predict endpoint. Check that Flask is running."]);
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Predict Robbery Offence";
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    if (!form.reportValidity()) {
      const firstInvalid = form.querySelector(":invalid");
      firstInvalid?.focus();
      return;
    }
    runPrediction(getFormPayload());
  });

  // ------------------------------------------------------------
  // 6. Load Unseen Held-Out Test Cases (/api/sample-test)
  // ------------------------------------------------------------
  async function loadUnseenTestSample(offenceFilter = "") {
    const query = offenceFilter ? `?offence=${encodeURIComponent(offenceFilter)}` : "";
    try {
      const res = await fetch(`/api/sample-test${query}`);
      const sample = await res.json();
      if (!res.ok) {
        showServerError([sample.error || "Failed to load test sample."]);
        return;
      }
      currentGroundTruth = {
        test_index: sample.test_index,
        actual_offence: sample.actual_offence,
      };
      populateForm(sample.record);
      await runPrediction(sample.record);
    } catch {
      showServerError(["Could not load unseen test sample from /api/sample-test."]);
    }
  }

  loadRandomBtn.addEventListener("click", () => loadUnseenTestSample(""));
  loadByOffenceBtn.addEventListener("click", () => {
    loadUnseenTestSample(testOffenceSelect.value);
  });

  copyJsonBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(postmanPreEl.textContent);
      copyJsonBtn.textContent = "Copied!";
      setTimeout(() => {
        copyJsonBtn.textContent = "Copy JSON";
      }, 1500);
    } catch {
      statusRegion.textContent = "Copy failed; select the JSON text manually.";
    }
  });

  // Initial preview & warm metadata
  updatePostmanPreview();
  ensureMetadata().catch(() => {});
})();
