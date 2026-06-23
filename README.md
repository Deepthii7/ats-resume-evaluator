# ⚡ ATS Resume Evaluator — AI-Powered Resume Screening

A full-stack web application that evaluates resumes against job descriptions using **TF-IDF** keyword matching and **SBERT** semantic understanding.

---

## 🚀 Quick Start

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. First-time setup (downloads NLP models)

```bash
python setup.py
```

### 3. Run the application

```bash
python app.py
```

### 4. Open your browser

```
http://localhost:5000
```

---

## 📁 Project Structure

```
ats_project/
│
├── app.py                    ← Flask routes & main logic
├── setup.py                  ← First-time setup script
├── requirements.txt          ← Python dependencies
│
├── services/                 ← NLP service modules
│   ├── parser_service.py     ← PDF/DOCX text extraction
│   ├── preprocess_service.py ← Text cleaning & lemmatization
│   ├── tfidf_service.py      ← TF-IDF keyword matching
│   ├── sbert_service.py      ← SBERT semantic matching
│   ├── skill_service.py      ← Skill extraction & gap analysis
│   └── report_service.py     ← PDF report generation
│
├── templates/
│   ├── index.html            ← Upload page
│   └── dashboard.html        ← Results dashboard
│
├── static/
│   ├── css/
│   │   ├── style.css         ← Main stylesheet
│   │   └── dashboard.css     ← Dashboard styles
│   └── js/
│       ├── main.js           ← Upload page logic
│       └── dashboard.js      ← Dashboard & Chart.js logic
│
├── uploads/                  ← Temp uploaded files
└── models/                   ← Downloaded NLP models
```

---

## 🛠 How It Works

### Scoring Formula
```
Final ATS Score = (40% × TF-IDF Score) + (60% × SBERT Score)
```

| Component | Weight | Description |
|-----------|--------|-------------|
| **TF-IDF** | 40% | Keyword frequency matching — counts important words |
| **SBERT** | 60% | Semantic matching — understands meaning & context |

### Pipeline
```
Resume Upload
    ↓
Text Extraction (pdfplumber / PyMuPDF / python-docx)
    ↓
Text Preprocessing (lowercase → remove stopwords → lemmatize)
    ↓
TF-IDF Vectorization → Cosine Similarity → Score
    ↓
SBERT Encoding → Cosine Similarity → Score
    ↓
Hybrid Score = 40% TF-IDF + 60% SBERT
    ↓
Skill Extraction (predefined skill list matching)
    ↓
Recommendations Generation
    ↓
Dashboard Display + PDF Report
```

---

## 📊 Features

- ✅ Upload PDF and DOCX resumes (up to 10MB each)
- ✅ TF-IDF keyword similarity scoring
- ✅ SBERT semantic similarity scoring
- ✅ Hybrid ATS Score (40/60 weighted)
- ✅ Skill gap analysis (matched vs missing skills)
- ✅ Multiple resume upload and ranking
- ✅ Personalized recommendations
- ✅ Interactive Chart.js visualizations
- ✅ Animated score ring and counters
- ✅ Downloadable PDF report
- ✅ Professional Steel Blue UI theme
- ✅ Drag & drop file upload
- ✅ Responsive design

---

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Home/upload page |
| `GET` | `/dashboard` | Results dashboard |
| `POST` | `/upload` | Upload resume files |
| `POST` | `/analyze` | Run ATS analysis |
| `POST` | `/download-report` | Download PDF report |

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Web framework |
| `flask-cors` | Cross-origin requests |
| `scikit-learn` | TF-IDF vectorization |
| `sentence-transformers` | SBERT semantic model |
| `nltk` | Stopwords, lemmatization |
| `pdfplumber` | PDF text extraction |
| `PyMuPDF` | PDF fallback parser |
| `python-docx` | DOCX text extraction |
| `reportlab` | PDF report generation |
| `numpy`, `pandas` | Data utilities |

---

## 💡 Tips for Best Results

1. Use **plain text** resumes (not scanned images)
2. Paste the **full job description** for accurate matching
3. Ensure your resume is in **selectable text** PDF format
4. A score of **65%+** is generally considered a good ATS match

---

## 🔮 Future Scope

- LLM-powered suggestions (GPT-4 integration)
- Recruiter dashboard with multi-applicant comparison
- User authentication and resume history
- Cloud deployment (AWS/GCP/Railway)
- Resume rewriting assistant
