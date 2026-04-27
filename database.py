import json
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "resume_screening.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS candidate (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                score REAL NOT NULL,
                skills TEXT NOT NULL,
                matched_skills TEXT NOT NULL,
                missing_skills TEXT NOT NULL,
                education TEXT,
                experience TEXT,
                resume_path TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def row_to_candidate(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"] or "",
        "phone": row["phone"] or "",
        "score": round(row["score"], 2),
        "skills": json.loads(row["skills"] or "[]"),
        "matched_skills": json.loads(row["matched_skills"] or "[]"),
        "missing_skills": json.loads(row["missing_skills"] or "[]"),
        "education": row["education"] or "",
        "experience": row["experience"] or "",
        "resume_path": row["resume_path"],
        "original_filename": row["original_filename"],
        "created_at": row["created_at"],
        "download_url": f"/download/{row['resume_path']}",
    }


class CandidateRepository:
    def ensure_ready(self):
        init_db()

    def create_candidate(
        self,
        name,
        email,
        phone,
        skills,
        education,
        experience,
        score,
        matched_skills,
        missing_skills,
        resume_path,
        original_filename,
    ):
        self.ensure_ready()
        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO candidate (
                    name, email, phone, score, skills, matched_skills, missing_skills,
                    education, experience, resume_path, original_filename
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    email,
                    phone,
                    score,
                    json.dumps(skills),
                    json.dumps(matched_skills),
                    json.dumps(missing_skills),
                    education,
                    experience,
                    resume_path,
                    original_filename,
                ),
            )
            candidate_id = cursor.lastrowid
        return self.get_candidate(candidate_id)

    def get_candidate(self, candidate_id):
        self.ensure_ready()
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM candidate WHERE id = ?", (candidate_id,)).fetchone()
        return row_to_candidate(row) if row else None

    def list_candidates(self, min_score=None, skill=""):
        self.ensure_ready()
        query = "SELECT * FROM candidate"
        params = []
        clauses = []

        if min_score is not None:
            clauses.append("score >= ?")
            params.append(min_score)

        if skill:
            clauses.append("LOWER(skills) LIKE ?")
            params.append(f"%{skill.lower()}%")

        if clauses:
            query += " WHERE " + " AND ".join(clauses)

        query += " ORDER BY score DESC, created_at DESC"

        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [row_to_candidate(row) for row in rows]

    def delete_candidate(self, candidate_id):
        self.ensure_ready()
        with get_connection() as conn:
            conn.execute("DELETE FROM candidate WHERE id = ?", (candidate_id,))
