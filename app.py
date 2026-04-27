import os
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

from database import CandidateRepository, init_db
from matcher import calculate_match
from parser import extract_resume_details


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
ALLOWED_EXTENSIONS = {"pdf", "docx"}

app = Flask(__name__)
CORS(app)
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

UPLOAD_DIR.mkdir(exist_ok=True)
init_db()
repo = CandidateRepository()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/candidates", methods=["GET"])
def list_candidates():
    min_score = request.args.get("min_score", type=float)
    skill = request.args.get("skill", "").strip()
    candidates = repo.list_candidates(min_score=min_score, skill=skill)
    return jsonify({"candidates": candidates})


@app.route("/api/upload", methods=["POST"])
def upload_resumes():
    job_description = request.form.get("job_description", "").strip()
    files = request.files.getlist("resumes")

    if not job_description:
        return jsonify({"error": "Job description is required."}), 400

    if not files or all(file.filename == "" for file in files):
        return jsonify({"error": "Upload at least one PDF or DOCX resume."}), 400

    results = []
    errors = []

    for file in files:
        if file.filename == "":
            continue

        if not allowed_file(file.filename):
            errors.append({"file": file.filename, "error": "Only PDF and DOCX files are supported."})
            continue

        original_name = secure_filename(file.filename)
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
        stored_name = f"{timestamp}_{original_name}"
        resume_path = UPLOAD_DIR / stored_name
        file.save(resume_path)

        try:
            details = extract_resume_details(resume_path)
            match = calculate_match(details["text"], job_description, details["skills"])
            candidate = repo.create_candidate(
                name=details["name"],
                email=details["email"],
                phone=details["phone"],
                skills=details["skills"],
                education=details["education"],
                experience=details["experience"],
                score=match["score"],
                matched_skills=match["matched_skills"],
                missing_skills=match["missing_skills"],
                resume_path=stored_name,
                original_filename=original_name,
            )
            results.append(candidate)
        except Exception as exc:
            errors.append({"file": file.filename, "error": str(exc)})

    return jsonify({"candidates": results, "errors": errors})


@app.route("/api/candidates/<int:candidate_id>", methods=["DELETE"])
def delete_candidate(candidate_id):
    candidate = repo.get_candidate(candidate_id)
    if not candidate:
        return jsonify({"error": "Candidate not found."}), 404

    repo.delete_candidate(candidate_id)
    resume_path = UPLOAD_DIR / candidate["resume_path"]
    if resume_path.exists():
        os.remove(resume_path)

    return jsonify({"message": "Candidate deleted."})


@app.route("/download/<path:filename>")
def download_resume(filename):
    return send_from_directory(UPLOAD_DIR, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
