"""
ATS Resume Evaluation System - Main Flask Application
======================================================
This is the entry point of the application.
It defines all routes and connects frontend with backend services.
"""

import os
import json
import uuid
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Import our custom service modules
from services.parser_service import parse_resume
from services.preprocess_service import preprocess_text
from services.tfidf_service import compute_tfidf_score
from services.sbert_service import compute_sbert_score
from services.skill_service import extract_skills
from services.report_service import generate_pdf_report

# ─────────────────────────────────────────────
# App Configuration
# ─────────────────────────────────────────────
app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from frontend

# Upload folder and allowed extensions
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB limit

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

# Make sure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ─────────────────────────────────────────────
# Helper: Check Allowed File Extensions
# ─────────────────────────────────────────────
def allowed_file(filename):
    """Return True if the file extension is PDF or DOCX."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ─────────────────────────────────────────────
# Route: Home Page
# ─────────────────────────────────────────────
@app.route("/")
def index():
    """Render the main upload page."""
    return render_template("index.html")


# ─────────────────────────────────────────────
# Route: Dashboard Page
# ─────────────────────────────────────────────
@app.route("/dashboard")
def dashboard():
    """Render the results dashboard page."""
    return render_template("dashboard.html")


# ─────────────────────────────────────────────
# API Route: Upload Resume(s)
# ─────────────────────────────────────────────
@app.route("/upload", methods=["POST"])
def upload_resume():
    """
    Handle resume file uploads.
    Accepts: PDF or DOCX files (max 10MB each)
    Returns: JSON with uploaded file info
    """
    if "resumes" not in request.files:
        return jsonify({"error": "No files uploaded"}), 400

    files = request.files.getlist("resumes")

    if not files or files[0].filename == "":
        return jsonify({"error": "No file selected"}), 400

    uploaded = []
    for file in files:
        if file and allowed_file(file.filename):
            # Create a unique filename to avoid conflicts
            original_name = secure_filename(file.filename)
            unique_name = f"{uuid.uuid4().hex}_{original_name}"
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
            file.save(save_path)
            uploaded.append({
                "original_name": original_name,
                "saved_as": unique_name,
                "path": save_path
            })
        else:
            return jsonify({"error": f"Invalid file type: {file.filename}. Only PDF/DOCX allowed."}), 400

    return jsonify({
        "message": f"{len(uploaded)} resume(s) uploaded successfully",
        "files": uploaded
    }), 200


# ─────────────────────────────────────────────
# API Route: Analyze Resume vs Job Description
# ─────────────────────────────────────────────
@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Core analysis endpoint.
    Input:  JSON with { files: [...], job_description: "..." }
    Output: JSON with scores, skills, recommendations
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data received"}), 400

    job_description = data.get("job_description", "").strip()
    files_info = data.get("files", [])

    # Validate inputs
    if not job_description:
        return jsonify({"error": "Job description cannot be empty"}), 400

    if not files_info:
        return jsonify({"error": "No resume files specified"}), 400

    results = []

    for file_info in files_info:
        try:
            file_path = file_info.get("path")
            original_name = file_info.get("original_name", "Resume")

            # Step 1: Parse resume text from file
            raw_text = parse_resume(file_path)

            if not raw_text or len(raw_text.strip()) < 50:
                results.append({
                    "name": original_name,
                    "error": "Could not extract text from resume"
                })
                continue

            # Step 2: Preprocess both texts
            clean_resume = preprocess_text(raw_text)
            clean_jd = preprocess_text(job_description)

            # Step 3: Compute TF-IDF similarity score
            tfidf_score = compute_tfidf_score(clean_resume, clean_jd)

            # Step 4: Compute SBERT semantic score
            sbert_score = compute_sbert_score(raw_text, job_description)

            # Step 5: Compute hybrid ATS score (40% TF-IDF + 60% SBERT)
            final_score = round((0.4 * tfidf_score) + (0.6 * sbert_score), 2)

            # Step 6: Extract matched and missing skills
            skill_data = extract_skills(raw_text, job_description)

            # Step 7: Generate recommendations
            recommendations = generate_recommendations(
                skill_data["missing_skills"], final_score
            )

            results.append({
                "name": original_name,
                "path": file_path,
                "tfidf_score": tfidf_score,
                "sbert_score": sbert_score,
                "final_score": final_score,
                "matched_skills": skill_data["matched_skills"],
                "missing_skills": skill_data["missing_skills"],
                "skill_coverage": skill_data["coverage_percent"],
                "recommendations": recommendations,
                "raw_text": raw_text[:500]  # Preview only
            })

        except Exception as e:
            results.append({
                "name": file_info.get("original_name", "Unknown"),
                "error": str(e)
            })

    # Sort by final_score descending (ranking)
    valid_results = [r for r in results if "error" not in r]
    error_results = [r for r in results if "error" in r]
    valid_results.sort(key=lambda x: x["final_score"], reverse=True)

    # Add rank numbers
    for i, r in enumerate(valid_results):
        r["rank"] = i + 1

    return jsonify({
        "results": valid_results + error_results,
        "total": len(results),
        "analyzed": len(valid_results)
    }), 200


# ─────────────────────────────────────────────
# API Route: Download PDF Report
# ─────────────────────────────────────────────
@app.route("/download-report", methods=["POST"])
def download_report():
    """
    Generate and download a PDF report for a single resume result.
    Input:  JSON with result data
    Returns: PDF file
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "No result data provided"}), 400

    try:
        pdf_path = generate_pdf_report(data)
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f"ATS_Report_{data.get('name', 'Resume').replace(' ', '_')}.pdf",
            mimetype="application/pdf"
        )
    except Exception as e:
        return jsonify({"error": f"Report generation failed: {str(e)}"}), 500


# ─────────────────────────────────────────────
# Helper: Generate Recommendations
# ─────────────────────────────────────────────
def generate_recommendations(missing_skills, final_score):
    """
    Generate actionable recommendations based on missing skills and score.
    Returns a list of recommendation strings.
    """
    recs = []

    if final_score < 40:
        recs.append("Your resume needs significant improvement to pass ATS filters. Consider a complete rewrite targeting this job.")
        recs.append("Research the company and mirror their exact language and terminology in your resume.")

    elif final_score < 60:
        recs.append("Your resume is partially matching. Focus on adding relevant keywords from the job description.")
        recs.append("Quantify your achievements with numbers and metrics to strengthen impact.")

    elif final_score < 80:
        recs.append("Good match! Fine-tune keyword density and ensure all key skills are explicitly mentioned.")
        recs.append("Add a professional summary section that directly mirrors the job requirements.")

    else:
        recs.append("Excellent ATS match! Your resume is well-optimized for this position.")
        recs.append("Focus on preparing for interviews since your resume should pass the ATS filter.")

    # Skill-specific recommendations
    if missing_skills:
        top_missing = missing_skills[:5]
        recs.append(f"Add these missing skills if you have experience: {', '.join(top_missing)}.")
        recs.append("Consider taking online courses or certifications for skills you lack.")

    recs.append("Use standard section headings: Work Experience, Education, Skills, Certifications.")
    recs.append("Avoid using tables, graphics, or columns — ATS parsers struggle with complex layouts.")
    recs.append("Save your resume as a plain PDF with selectable text, not a scanned image.")

    return recs[:6]  # Return max 6 recommendations


# ─────────────────────────────────────────────
# Run the App
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  ATS Resume Evaluation System")
    print("  Starting server at http://localhost:5001")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=5001)
