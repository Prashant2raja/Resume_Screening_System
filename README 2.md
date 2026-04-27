# AI Resume Screening System

A Flask-based resume screening dashboard that uploads PDF/DOCX resumes, extracts candidate details, compares resumes against a job description with TF-IDF and cosine similarity, then ranks candidates by match percentage.

## Features

- Upload multiple PDF and DOCX resumes
- Extract name, email, phone, skills, education, and experience
- Enter a job description manually
- Rank resumes using TF-IDF, cosine similarity, and skill coverage
- View candidate name, match score, matched skills, missing skills, and resume download
- Filter candidates by minimum score and skill
- Store results in SQLite

## Setup

```bash
cd /Users/prashantsingh/Desktop/PythonProject
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Notes

- The database file is created automatically as `resume_screening.db`.
- Uploaded resumes are stored in `uploads/`.
- Add more skills in `parser.py` under `SKILL_KEYWORDS`.
- For MySQL, replace `database.py` with a MySQL connector or SQLAlchemy configuration.
