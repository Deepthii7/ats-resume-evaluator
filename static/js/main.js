/**
 * main.js
 * =======
 * Handles the upload page logic:
 * - File drag & drop
 * - File validation
 * - Upload to Flask backend
 * - Trigger analysis
 * - Loading state management
 */

// ─────────────────────────────────────────────
// State
// ─────────────────────────────────────────────
let selectedFiles = [];       // Files selected by user
let uploadedFileInfos = [];   // Response data after upload

// ─────────────────────────────────────────────
// DOM References
// ─────────────────────────────────────────────
const dropZone      = document.getElementById("dropZone");
const fileInput     = document.getElementById("fileInput");
const fileList      = document.getElementById("fileList");
const uploadBtn     = document.getElementById("uploadBtn");
const analyzeBtn    = document.getElementById("analyzeBtn");
const loadingOverlay = document.getElementById("loadingOverlay");

// ─────────────────────────────────────────────
// Drag & Drop Events
// ─────────────────────────────────────────────
dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("drag-over");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("drag-over");
});

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("drag-over");
  const droppedFiles = Array.from(e.dataTransfer.files);
  addFiles(droppedFiles);
});

// Click on drop zone to open file picker
dropZone.addEventListener("click", (e) => {
  if (e.target.tagName !== "BUTTON") {
    fileInput.click();
  }
});

// File input change
fileInput.addEventListener("change", () => {
  addFiles(Array.from(fileInput.files));
});

// ─────────────────────────────────────────────
// Add Files to State
// ─────────────────────────────────────────────
function addFiles(files) {
  const MAX_SIZE = 10 * 1024 * 1024; // 10MB

  files.forEach(file => {
    // Validate file type
    const ext = file.name.split(".").pop().toLowerCase();
    if (!["pdf", "docx"].includes(ext)) {
      showError(`Invalid file type: ${file.name}. Only PDF and DOCX are allowed.`);
      return;
    }

    // Validate file size
    if (file.size > MAX_SIZE) {
      showError(`File too large: ${file.name}. Maximum size is 10MB.`);
      return;
    }

    // Avoid duplicates
    if (selectedFiles.find(f => f.name === file.name && f.size === file.size)) {
      return;
    }

    selectedFiles.push(file);
  });

  renderFileList();
  updateButtons();
  // Reset uploaded state when files change
  uploadedFileInfos = [];
  updateButtons();
}

// ─────────────────────────────────────────────
// Render File List UI
// ─────────────────────────────────────────────
function renderFileList() {
  if (selectedFiles.length === 0) {
    fileList.classList.add("hidden");
    return;
  }

  fileList.classList.remove("hidden");
  fileList.innerHTML = selectedFiles.map((file, index) => {
    const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
    const icon = file.name.endsWith(".pdf") ? "📕" : "📘";
    return `
      <div class="file-item">
        <span class="file-item-icon">${icon}</span>
        <span class="file-item-name">${escapeHtml(file.name)}</span>
        <span class="file-item-size">${sizeMB} MB</span>
        <button class="file-item-remove" onclick="removeFile(${index})" title="Remove">✕</button>
      </div>
    `;
  }).join("");
}

// ─────────────────────────────────────────────
// Remove File
// ─────────────────────────────────────────────
function removeFile(index) {
  selectedFiles.splice(index, 1);
  uploadedFileInfos = [];
  renderFileList();
  updateButtons();
}

// ─────────────────────────────────────────────
// Update Button States
// ─────────────────────────────────────────────
function updateButtons() {
  const hasFiles = selectedFiles.length > 0;
  const hasJD = document.getElementById("jobDescription").value.trim().length > 0;
  const isUploaded = uploadedFileInfos.length > 0;

  uploadBtn.disabled = !hasFiles;
  analyzeBtn.disabled = !(isUploaded && hasJD);
}

// ─────────────────────────────────────────────
// Upload Files to Backend
// ─────────────────────────────────────────────
async function uploadFiles() {
  if (selectedFiles.length === 0) {
    showError("Please select at least one resume file.");
    return;
  }

  hideError();
  const progress = document.getElementById("uploadProgress");
  const fill = document.getElementById("uploadFill");
  const label = document.getElementById("uploadLabel");

  progress.classList.remove("hidden");
  fill.style.width = "10%";
  label.textContent = "Uploading...";
  uploadBtn.disabled = true;

  const formData = new FormData();
  selectedFiles.forEach(file => formData.append("resumes", file));

  try {
    // Animate progress
    let prog = 10;
    const interval = setInterval(() => {
      if (prog < 85) {
        prog += 10;
        fill.style.width = prog + "%";
      }
    }, 200);

    const response = await fetch("/upload", {
      method: "POST",
      body: formData
    });

    clearInterval(interval);
    fill.style.width = "100%";

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Upload failed");
    }

    uploadedFileInfos = data.files;
    label.textContent = `✅ ${data.message}`;

    // Update upload button to show success
    uploadBtn.innerHTML = `<span class="btn-icon">✅</span> Uploaded Successfully`;
    uploadBtn.style.background = "#27AE60";

    updateButtons();

  } catch (err) {
    fill.style.width = "0%";
    label.textContent = "Upload failed";
    showError(err.message || "Upload failed. Please try again.");
    uploadBtn.disabled = false;
    uploadBtn.innerHTML = `<span class="btn-icon">⬆</span> Upload Resume(s)`;
    uploadBtn.style.background = "";
  }
}

// ─────────────────────────────────────────────
// Analyze Resumes
// ─────────────────────────────────────────────
async function analyzeResumes() {
  const jd = document.getElementById("jobDescription").value.trim();

  if (!jd) {
    showError("Please enter a job description before analyzing.");
    return;
  }

  if (uploadedFileInfos.length === 0) {
    showError("Please upload resume files first.");
    return;
  }

  hideError();
  showLoading();

  // Animate loading steps
  const steps = ["step1", "step2", "step3", "step4", "step5"];
  let stepIndex = 0;
  const stepInterval = setInterval(() => {
    if (stepIndex < steps.length) {
      // Mark previous as done
      if (stepIndex > 0) {
        const prev = document.getElementById(steps[stepIndex - 1]);
        prev.classList.remove("active");
        prev.classList.add("done");
        prev.textContent = "✅ " + prev.textContent.replace("📄 ", "").replace("🔠 ", "").replace("🧠 ", "").replace("🎯 ", "").replace("✅ ", "");
      }
      document.getElementById(steps[stepIndex]).classList.add("active");
      stepIndex++;
    }
  }, 1000);

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        job_description: jd,
        files: uploadedFileInfos
      })
    });

    clearInterval(stepInterval);

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Analysis failed");
    }

    if (!data.results || data.results.length === 0) {
      throw new Error("No results returned from analysis.");
    }

    // Store results in sessionStorage for dashboard
    sessionStorage.setItem("atsResults", JSON.stringify(data));
    sessionStorage.setItem("jobDescription", jd);

    // Navigate to dashboard
    window.location.href = "/dashboard";

  } catch (err) {
    clearInterval(stepInterval);
    hideLoading();
    showError(err.message || "Analysis failed. Please try again.");
  }
}

// ─────────────────────────────────────────────
// Job Description Helpers
// ─────────────────────────────────────────────
function updateCharCount() {
  const count = document.getElementById("jobDescription").value.length;
  document.getElementById("charCount").textContent = `${count.toLocaleString()} characters`;
  updateButtons();
}

function clearJD() {
  document.getElementById("jobDescription").value = "";
  updateCharCount();
}

async function pasteJD() {
  try {
    const text = await navigator.clipboard.readText();
    document.getElementById("jobDescription").value = text;
    updateCharCount();
  } catch (e) {
    showError("Could not paste from clipboard. Please paste manually.");
  }
}

function loadSampleJD() {
  const sample = `Software Engineer - Backend (Python)

We are looking for a talented Backend Software Engineer to join our growing team.

Requirements:
• 3+ years of experience with Python development
• Strong proficiency in Flask or Django web frameworks
• Experience with REST API design and implementation
• Proficiency with SQL databases (PostgreSQL preferred) and NoSQL (MongoDB or Redis)
• Experience with Docker and containerization
• Familiarity with AWS or GCP cloud platforms
• Knowledge of Git and CI/CD pipelines
• Understanding of microservices architecture
• Experience with Agile/Scrum development methodology

Nice to Have:
• Experience with Kubernetes
• Knowledge of machine learning frameworks (scikit-learn, TensorFlow)
• Experience with message queues (Kafka, RabbitMQ)
• Familiarity with Elasticsearch

Skills Required:
Python, Flask, Django, PostgreSQL, MongoDB, Redis, Docker, AWS, Git, GitHub, 
REST API, Agile, Scrum, Linux, Bash, pytest, CI/CD, Microservices`;

  document.getElementById("jobDescription").value = sample;
  updateCharCount();
}

// ─────────────────────────────────────────────
// Loading State
// ─────────────────────────────────────────────
function showLoading() {
  loadingOverlay.classList.remove("hidden");
}

function hideLoading() {
  loadingOverlay.classList.add("hidden");
}

// ─────────────────────────────────────────────
// Error Handling
// ─────────────────────────────────────────────
function showError(msg) {
  const banner = document.getElementById("error-banner");
  document.getElementById("error-text").textContent = msg;
  banner.classList.remove("hidden");
  banner.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function hideError() {
  document.getElementById("error-banner").classList.add("hidden");
}

// ─────────────────────────────────────────────
// Utility
// ─────────────────────────────────────────────
function escapeHtml(text) {
  const div = document.createElement("div");
  div.appendChild(document.createTextNode(text));
  return div.innerHTML;
}

// Initial state
updateButtons();
