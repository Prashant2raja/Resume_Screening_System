import re
from pathlib import Path

import docx
import pdfplumber


SKILL_KEYWORDS = [
    "Java",
    "Python",
    "Spring Boot",
    "React",
    "JavaScript",
    "TypeScript",
    "Node.js",
    "Flask",
    "FastAPI",
    "Django",
    "MySQL",
    "PostgreSQL",
    "SQLite",
    "MongoDB",
    "REST API",
    "GraphQL",
    "AWS",
    "Azure",
    "Docker",
    "Kubernetes",
    "Git",
    "HTML",
    "CSS",
    "Machine Learning",
    "NLP",
    "Scikit-learn",
    "Pandas",
    "NumPy",
    "Linux",
]


def extract_text_from_pdf(path):
    pages = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n".join(pages)


def extract_text_from_docx(path):
    document = docx.Document(path)
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


def extract_text(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return extract_text_from_pdf(path)
    if suffix == ".docx":
        return extract_text_from_docx(path)
    raise ValueError("Unsupported file type.")


def clean_text(text):
    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_email(text):
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else ""


def parse_phone(text):
    match = re.search(r"(\+?\d[\d\s().-]{8,}\d)", text)
    return match.group(0).strip() if match else ""


def parse_name(text, email):
    for line in text.splitlines()[:8]:
        line = line.strip()
        if not line or "resume" in line.lower() or "curriculum" in line.lower():
            continue
        if email and email in line:
            continue
        if len(line.split()) <= 5 and not any(char.isdigit() for char in line):
            return line
    return "Unknown Candidate"


def parse_skills(text):
    lower_text = text.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        if skill_present(skill, lower_text):
            found.append(skill)
    return found


def skill_present(skill, lower_text):
    if skill == "REST API":
        return bool(re.search(r"\brest(?:ful)?\s+apis?\b", lower_text))

    pattern = r"\b" + re.escape(skill.lower()).replace(r"\ ", r"\s+") + r"\b"
    return bool(re.search(pattern, lower_text))


def extract_section(text, heading_keywords, max_lines=8):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for index, line in enumerate(lines):
        if any(keyword in line.lower() for keyword in heading_keywords):
            section = lines[index + 1 : index + 1 + max_lines]
            return "\n".join(section)
    return ""


def extract_resume_details(path):
    text = clean_text(extract_text(path))
    if not text:
        raise ValueError("Could not extract text from this resume.")

    email = parse_email(text)
    return {
        "text": text,
        "name": parse_name(text, email),
        "email": email,
        "phone": parse_phone(text),
        "skills": parse_skills(text),
        "education": extract_section(text, ["education", "academic", "qualification"]),
        "experience": extract_section(text, ["experience", "employment", "work history"]),
    }
