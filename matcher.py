from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from parser import SKILL_KEYWORDS, skill_present


def normalize_skill(skill):
    return skill.lower().replace(".", "").replace("-", " ").strip()


def find_skills_in_text(text):
    lower_text = text.lower()
    skills = []
    for skill in SKILL_KEYWORDS:
        if skill_present(skill, lower_text):
            skills.append(skill)
    return skills


def calculate_match(resume_text, job_description, resume_skills):
    documents = [job_description, resume_text]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(documents)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

    jd_skills = find_skills_in_text(job_description)
    resume_skill_set = {normalize_skill(skill) for skill in resume_skills}
    matched_skills = [skill for skill in jd_skills if normalize_skill(skill) in resume_skill_set]
    missing_skills = [skill for skill in jd_skills if normalize_skill(skill) not in resume_skill_set]

    skill_score = len(matched_skills) / len(jd_skills) if jd_skills else 0
    final_score = float((similarity * 0.65 + skill_score * 0.35) * 100)

    return {
        "score": round(final_score, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
    }
