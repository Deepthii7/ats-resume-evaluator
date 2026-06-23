/**
 * dashboard.js
 * ============
 * Handles the results dashboard:
 * - Load results from sessionStorage
 * - Render ATS score circle animation
 * - Render skill tags
 * - Render Chart.js charts
 * - Render ranking table
 * - Handle report download
 */

// ─────────────────────────────────────────────
// State
// ─────────────────────────────────────────────
let allResults = [];
let activeIndex = 0;
let scoreChart = null;

// ─────────────────────────────────────────────
// Init on Page Load
// ─────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  const raw = sessionStorage.getItem("atsResults");

  if (!raw) {
    document.getElementById("dashMain").classList.add("hidden");
    document.getElementById("noResults").classList.remove("hidden");
    return;
  }

  try {
    const data = JSON.parse(raw);
    allResults = data.results || [];

    if (allResults.length === 0) {
      document.getElementById("dashMain").classList.add("hidden");
      document.getElementById("noResults").classList.remove("hidden");
      return;
    }

    // Update header
    const analyzed = allResults.filter(r => !r.error).length;
    document.getElementById("dashSubtitle").textContent =
      `${analyzed} resume${analyzed > 1 ? "s" : ""} analyzed`;

    // Summary chips
    renderSummaryChips(allResults);

    // Build resume tabs (for multiple resumes)
    renderResumeTabs();

    // Show first result
    renderResult(activeIndex);

    // Ranking table (always shown if 2+ resumes)
    if (allResults.filter(r => !r.error).length >= 1) {
      renderRankingTable();
    }

  } catch (e) {
    console.error("Failed to parse results:", e);
    document.getElementById("dashMain").classList.add("hidden");
    document.getElementById("noResults").classList.remove("hidden");
  }
});

// ─────────────────────────────────────────────
// Summary Chips
// ─────────────────────────────────────────────
function renderSummaryChips(results) {
  const valid = results.filter(r => !r.error);
  if (valid.length === 0) return;

  const topScore = Math.max(...valid.map(r => r.final_score));
  const topResume = valid.find(r => r.final_score === topScore);

  const container = document.getElementById("summaryChips");
  container.innerHTML = `
    <div class="summary-chip chip-analyzed">${valid.length} Resume${valid.length > 1 ? "s" : ""} Analyzed</div>
    <div class="summary-chip chip-top">Top Match: ${topScore.toFixed(1)}%</div>
  `;
}

// ─────────────────────────────────────────────
// Resume Tabs (for multiple resumes)
// ─────────────────────────────────────────────
function renderResumeTabs() {
  const container = document.getElementById("resumeSelector");
  const valid = allResults.filter(r => !r.error);

  if (valid.length <= 1) {
    container.style.display = "none";
    return;
  }

  container.innerHTML = valid.map((r, i) => `
    <button
      class="resume-tab ${i === 0 ? "active" : ""}"
      onclick="switchResume(${allResults.indexOf(r)})"
      id="tab-${allResults.indexOf(r)}"
    >
      ${escapeHtml(r.name)}
      <span style="margin-left:6px;opacity:0.7;font-size:0.75rem">${r.final_score.toFixed(1)}%</span>
    </button>
  `).join("");
}

// ─────────────────────────────────────────────
// Switch Active Resume
// ─────────────────────────────────────────────
function switchResume(index) {
  activeIndex = index;

  // Update tabs
  document.querySelectorAll(".resume-tab").forEach((tab, i) => {
    tab.classList.toggle("active", parseInt(tab.id.split("-")[1]) === index);
  });

  renderResult(index);
}

// ─────────────────────────────────────────────
// Render a Single Resume Result
// ─────────────────────────────────────────────
function renderResult(index) {
  const result = allResults[index];
  if (!result || result.error) return;

  // ── ATS Score Circle ──
  animateScoreRing(result.final_score);
  animateCounter("atsScoreVal", result.final_score);
  document.getElementById("atsLabel").textContent = scoreLabel(result.final_score);
  document.getElementById("tfidfVal").textContent = result.tfidf_score.toFixed(1) + "%";
  document.getElementById("sbertVal").textContent = result.sbert_score.toFixed(1) + "%";

  // ── Skill Coverage ──
  document.getElementById("skillCoverage").textContent = result.skill_coverage + "%";
  document.getElementById("skillMeterFill").style.width = result.skill_coverage + "%";
  animateCounter("matchedCount", result.matched_skills.length, 0);
  animateCounter("missingCount", result.missing_skills.length, 0);

  // ── Chart ──
  renderScoreChart(result);

  // ── Skills Tags ──
  renderSkillTags("matchedSkillsTags", result.matched_skills, "matched");
  document.getElementById("matchedBadge").textContent = result.matched_skills.length;

  renderSkillTags("missingSkillsTags", result.missing_skills, "missing");
  document.getElementById("missingBadge").textContent = result.missing_skills.length;

  // ── Recommendations ──
  renderRecommendations(result.recommendations);
}

// ─────────────────────────────────────────────
// Animate Score Ring (SVG)
// ─────────────────────────────────────────────
function animateScoreRing(score) {
  const ring = document.getElementById("atsRing");
  const circumference = 2 * Math.PI * 80; // r=80
  const offset = circumference - (score / 100) * circumference;

  // Add gradient definition to SVG
  const svg = ring.closest("svg");
  if (!svg.querySelector("defs")) {
    const defs = document.createElementNS("http://www.w3.org/2000/svg", "defs");
    defs.innerHTML = `
      <linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#4682B4"/>
        <stop offset="100%" style="stop-color:#00C9A7"/>
      </linearGradient>
    `;
    svg.insertBefore(defs, svg.firstChild);
  }

  ring.style.stroke = "url(#scoreGradient)";

  setTimeout(() => {
    ring.style.strokeDashoffset = offset;
  }, 100);
}

// ─────────────────────────────────────────────
// Animate Counter
// ─────────────────────────────────────────────
function animateCounter(elementId, target, decimals = 1) {
  const el = document.getElementById(elementId);
  const duration = 1200;
  const start = performance.now();
  const startVal = 0;

  function update(timestamp) {
    const progress = Math.min((timestamp - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = startVal + eased * (target - startVal);
    el.textContent = decimals > 0 ? current.toFixed(decimals) : Math.round(current);
    if (progress < 1) requestAnimationFrame(update);
  }

  requestAnimationFrame(update);
}

// ─────────────────────────────────────────────
// Render Score Chart (Chart.js Radar/Bar)
// ─────────────────────────────────────────────
function renderScoreChart(result) {
  const ctx = document.getElementById("scoreChart");

  if (scoreChart) {
    scoreChart.destroy();
  }

  scoreChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["TF-IDF\nKeyword", "SBERT\nSemantic", "Final ATS\nScore", "Skill\nCoverage"],
      datasets: [{
        label: "Score (%)",
        data: [
          result.tfidf_score,
          result.sbert_score,
          result.final_score,
          result.skill_coverage
        ],
        backgroundColor: [
          "rgba(70, 130, 180, 0.8)",
          "rgba(0, 201, 167, 0.8)",
          "rgba(46, 96, 150, 0.9)",
          "rgba(244, 162, 97, 0.8)"
        ],
        borderColor: [
          "#4682B4",
          "#00C9A7",
          "#2e6096",
          "#F4A261"
        ],
        borderWidth: 2,
        borderRadius: 8,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => ` ${ctx.parsed.y.toFixed(1)}%`
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 100,
          ticks: {
            callback: (v) => v + "%",
            font: { family: "DM Sans", size: 11 },
            color: "#6b7a99"
          },
          grid: { color: "rgba(70,130,180,0.07)" }
        },
        x: {
          ticks: {
            font: { family: "DM Sans", size: 10 },
            color: "#6b7a99"
          },
          grid: { display: false }
        }
      },
      animation: {
        duration: 1000,
        easing: "easeOutQuart"
      }
    }
  });
}

// ─────────────────────────────────────────────
// Render Skill Tags
// ─────────────────────────────────────────────
function renderSkillTags(containerId, skills, type) {
  const container = document.getElementById(containerId);

  if (!skills || skills.length === 0) {
    container.innerHTML = `<p class="empty-state">${
      type === "matched"
        ? "No matching skills detected"
        : "No missing skills — great job! 🎉"
    }</p>`;
    return;
  }

  container.innerHTML = skills.map((skill, i) => `
    <span class="skill-tag ${type} anim-delay-${Math.min(i + 1, 6)}"
          style="animation-delay: ${i * 0.04}s">
      ${escapeHtml(skill)}
    </span>
  `).join("");
}

// ─────────────────────────────────────────────
// Render Recommendations
// ─────────────────────────────────────────────
function renderRecommendations(recs) {
  const grid = document.getElementById("recsGrid");

  if (!recs || recs.length === 0) {
    grid.innerHTML = `<p class="empty-state">No recommendations available.</p>`;
    return;
  }

  const icons = ["🎯", "📝", "🔑", "📚", "💡", "⚡"];
  grid.innerHTML = recs.map((rec, i) => `
    <div class="rec-item" style="animation-delay:${i * 0.08}s">
      <span class="rec-icon">${icons[i % icons.length]}</span>
      <p class="rec-text">${escapeHtml(rec)}</p>
    </div>
  `).join("");
}

// ─────────────────────────────────────────────
// Render Ranking Table
// ─────────────────────────────────────────────
function renderRankingTable() {
  const valid = allResults.filter(r => !r.error);
  const body = document.getElementById("rankingBody");
  const card = document.getElementById("rankingCard");

  if (valid.length < 2) {
    card.style.display = "none";
    return;
  }

  body.innerHTML = valid.map((r, i) => {
    const rank = r.rank || (i + 1);
    const rankClass = rank <= 3 ? `rank-${rank}` : "rank-other";
    const idx = allResults.indexOf(r);

    return `
      <tr>
        <td><span class="rank-badge ${rankClass}">${rank}</span></td>
        <td><strong>${escapeHtml(r.name)}</strong></td>
        <td class="score-bar-cell">
          <div class="score-cell-val">${r.tfidf_score.toFixed(1)}%</div>
          <div class="mini-bar"><div class="mini-bar-fill bar-tfidf" style="width:${r.tfidf_score}%"></div></div>
        </td>
        <td class="score-bar-cell">
          <div class="score-cell-val">${r.sbert_score.toFixed(1)}%</div>
          <div class="mini-bar"><div class="mini-bar-fill bar-sbert" style="width:${r.sbert_score}%"></div></div>
        </td>
        <td class="score-bar-cell">
          <div class="score-cell-val ${scoreColorClass(r.final_score)}">${r.final_score.toFixed(1)}%</div>
          <div class="mini-bar"><div class="mini-bar-fill bar-final" style="width:${r.final_score}%"></div></div>
        </td>
        <td>${r.skill_coverage}%</td>
        <td>
          <button class="view-btn" onclick="switchResume(${idx})">View Details</button>
        </td>
      </tr>
    `;
  }).join("");
}

// ─────────────────────────────────────────────
// Download PDF Report
// ─────────────────────────────────────────────
async function downloadReport() {
  const result = allResults[activeIndex];
  if (!result) return;

  const btn = document.getElementById("downloadBtn");
  btn.textContent = "⏳ Generating...";
  btn.disabled = true;

  try {
    const response = await fetch("/download-report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(result)
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.error || "Report generation failed");
    }

    // Download the PDF
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `ATS_Report_${result.name.replace(/\s+/g, "_")}.pdf`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    btn.textContent = "✅ Downloaded!";
    setTimeout(() => {
      btn.textContent = "⬇ Download PDF";
      btn.disabled = false;
    }, 2000);

  } catch (err) {
    btn.textContent = "❌ Failed — Try Again";
    btn.disabled = false;
    console.error("Report download failed:", err);
  }
}

// ─────────────────────────────────────────────
// Helpers
// ─────────────────────────────────────────────
function scoreLabel(score) {
  if (score >= 80) return "Excellent";
  if (score >= 65) return "Good";
  if (score >= 50) return "Fair";
  if (score >= 35) return "Weak";
  return "Poor";
}

function scoreColorClass(score) {
  if (score >= 75) return "score-excellent";
  if (score >= 55) return "score-good";
  if (score >= 35) return "score-fair";
  return "score-low";
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.appendChild(document.createTextNode(String(text)));
  return div.innerHTML;
}
