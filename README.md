# AI Resume Screening System

## Project Overview

The AI Resume Screening System is a web-based project that helps recruiters automatically screen resumes by comparing uploaded resumes with a job description. The system extracts useful information from each resume, checks important skills, calculates a matching score, and ranks candidates from highest match to lowest match.

This project was created to reduce manual resume checking time. Instead of reading every resume one by one, a recruiter can upload multiple resumes, enter the job description, and quickly see which candidates are most suitable.

## Main Objective

- Upload multiple resumes in PDF or DOCX format.
- Extract candidate information from resumes.
- Compare resume content with the job description.
- Calculate match percentage using NLP techniques.
- Show ranked candidates in a dashboard.
- Store candidate results in a database.
- Allow filtering by score and skill.

## Technologies Used

| Part | Technology |
| --- | --- |
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| Resume PDF Parsing | pdfplumber |
| Resume DOCX Parsing | python-docx |
| Machine Learning / NLP | scikit-learn |
| Matching Algorithm | TF-IDF Vectorizer, Cosine Similarity |
| API Format | REST API with JSON |

## Programming Language Used

This project mainly uses Python for backend logic.

Python is used for:

- Running the Flask server
- Handling API requests
- Uploading files
- Extracting resume text
- Parsing candidate details
- Matching resumes with job descriptions
- Storing and reading data from SQLite

JavaScript is used for frontend browser actions like form submission, API calls, table rendering, filtering, and deleting candidates.

## Database Used

This project uses SQLite as the database.

SQLite is a lightweight database that stores data in a local file. In this project, the database file is automatically created as:

```text
resume_screening.db
```

SQLite was used because:

- It does not require separate database installation.
- It is easy to run locally.
- It is suitable for college projects and prototypes.
- It works directly with Python using the built-in `sqlite3` module.

## Database Table

Table name:

```text
candidate
```

Columns:

| Column | Description |
| --- | --- |
| id | Unique candidate ID |
| name | Candidate name parsed from resume |
| email | Candidate email |
| phone | Candidate phone number |
| score | Resume matching score percentage |
| skills | Skills found in the resume |
| matched_skills | Skills found in both resume and job description |
| missing_skills | Skills required in job description but missing from resume |
| education | Education section extracted from resume |
| experience | Experience section extracted from resume |
| resume_path | Stored resume filename |
| original_filename | Original uploaded filename |
| created_at | Upload date and time |

## How Frontend and Backend Are Connected

The frontend is loaded from Flask using:

```python
@app.route("/")
def index():
    return render_template("index.html")
```

The browser page is written in:

```text
templates/index.html
static/css/style.css
static/js/app.js
```

When the recruiter uploads resumes and enters a job description, JavaScript sends the data to Flask using `fetch()`.

Example:

```javascript
fetch("/api/upload", {
  method: "POST",
  body: formData,
});
```

The Flask backend receives the request, processes the files, stores the result in SQLite, and sends JSON data back to the frontend. The frontend then displays the ranked candidates in the dashboard table.

## Project Flow

```text
Recruiter opens dashboard
        |
        v
Recruiter enters job description
        |
        v
Recruiter uploads PDF/DOCX resumes
        |
        v
Flask API receives files and job description
        |
        v
Resume text is extracted using pdfplumber or python-docx
        |
        v
Candidate details are parsed
        |
        v
Resume text is compared with job description
        |
        v
TF-IDF and cosine similarity calculate matching score
        |
        v
Candidate result is stored in SQLite database
        |
        v
Dashboard shows ranked candidate list
```

## Important Modules

### 1. Upload Module

This module accepts multiple resumes from the recruiter.

Supported file types:

- PDF
- DOCX

Uploaded files are stored in:

```text
uploads/
```

### 2. Resume Parsing Module

This module extracts text from resumes.

Libraries used:

- `pdfplumber` for PDF files
- `python-docx` for DOCX files

It extracts:

- Name
- Email
- Phone
- Skills
- Education
- Experience

### 3. Skill Matching Module

The system uses a predefined skill list in `parser.py`.

Example:

```python
SKILL_KEYWORDS = [
    "Java",
    "Python",
    "Spring Boot",
    "React",
    "MySQL",
    "AWS",
]
```

The system checks which skills are present in the resume and which required skills are missing.

### 4. Ranking Module

The ranking system uses:

- TF-IDF Vectorizer
- Cosine Similarity
- Skill matching score

TF-IDF converts resume text and job description text into numerical vectors. Cosine similarity checks how similar both documents are.

Final score is calculated using:

```text
65% text similarity + 35% skill matching
```

### 5. Dashboard Module

The dashboard displays:

- Candidate name
- Email and phone
- Match percentage
- Matched skills
- Missing skills
- Download resume button
- Delete button

It also supports:

- Filter by minimum score
- Filter by skill

## API Details

### 1. Home Page API

| Method | URL | Description |
| --- | --- | --- |
| GET | `/` | Opens the dashboard page |

Response:

```text
HTML page
```

### 2. Upload and Screen Resumes API

| Method | URL | Description |
| --- | --- | --- |
| POST | `/api/upload` | Uploads resumes and compares them with job description |

Request type:

```text
multipart/form-data
```

Request keys:

| Key | Type | Required | Description |
| --- | --- | --- | --- |
| job_description | text | Yes | Job description entered by recruiter |
| resumes | file | Yes | One or more PDF/DOCX resumes |

Example job description:

```text
Looking for Java developer with Spring Boot, MySQL, REST API, AWS knowledge.
```

Example response:

```json
{
  "candidates": [
    {
      "id": 1,
      "name": "PRASHANT KUMAR",
      "email": "example@gmail.com",
      "phone": "+91-XXXXXXXXXX",
      "score": 89.5,
      "skills": ["Java", "Spring Boot", "MySQL"],
      "matched_skills": ["Java", "Spring Boot"],
      "missing_skills": ["AWS"],
      "download_url": "/download/file.pdf"
    }
  ],
  "errors": []
}
```

### 3. Get Candidate List API

| Method | URL | Description |
| --- | --- | --- |
| GET | `/api/candidates` | Gets all screened candidates |

Optional query parameters:

| Parameter | Description |
| --- | --- |
| min_score | Shows candidates with score greater than or equal to this value |
| skill | Shows candidates containing this skill |

Example:

```text
/api/candidates?min_score=70&skill=Java
```

Example response:

```json
{
  "candidates": [
    {
      "id": 1,
      "name": "PRASHANT KUMAR",
      "score": 89.5,
      "matched_skills": ["Java", "Spring Boot"],
      "missing_skills": ["AWS"]
    }
  ]
}
```

### 4. Download Resume API

| Method | URL | Description |
| --- | --- | --- |
| GET | `/download/<filename>` | Downloads uploaded resume |

Example:

```text
/download/20260427081858422588_resume.pdf
```

### 5. Delete Candidate API

| Method | URL | Description |
| --- | --- | --- |
| DELETE | `/api/candidates/<candidate_id>` | Deletes candidate record and uploaded resume file |

Example:

```text
/api/candidates/1
```

Example response:

```json
{
  "message": "Candidate deleted."
}
```

## File Structure

```text
PythonProject/
├── app.py
├── database.py
├── matcher.py
├── parser.py
├── requirements.txt
├── README.md
├── resume_screening.db
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
└── uploads/
    └── .gitkeep
```

## File Explanation

| File | Purpose |
| --- | --- |
| app.py | Main Flask application, routes, upload handling, API endpoints |
| database.py | SQLite database connection and candidate table operations |
| parser.py | Resume text extraction and candidate detail parsing |
| matcher.py | TF-IDF, cosine similarity, skill matching, score calculation |
| requirements.txt | Python dependencies required for the project |
| templates/index.html | Main dashboard HTML page |
| static/css/style.css | Styling for dashboard UI |
| static/js/app.js | Frontend JavaScript for API calls and table rendering |
| uploads/ | Folder where uploaded resumes are saved |
| resume_screening.db | SQLite database file created automatically |

## How to Run the Project

### Step 1: Open Terminal

Go to the project folder:

```bash
cd /Users/prashantsingh/Desktop/PythonProject
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv .venv
```

### Step 3: Activate Virtual Environment

```bash
source .venv/bin/activate
```

### Step 4: Install Requirements

```bash
pip install -r requirements.txt
```

### Step 5: Run Flask App

```bash
python app.py
```

### Step 6: Open Browser

Open this URL:

```text
http://127.0.0.1:5000
```

## Where to Upload Resume Files

Do not manually copy files into the `uploads/` folder.

Open the dashboard in the browser:

```text
http://127.0.0.1:5000
```

Then:

1. Paste the job description in the textbox.
2. Click the file upload input.
3. Select one or more PDF/DOCX resumes.
4. Click `Screen resumes`.
5. View ranked candidates in the dashboard.

The backend will automatically save uploaded resumes inside:

```text
uploads/
```

## Example Input

Job description:

```text
Looking for Java developer with Spring Boot, MySQL, REST API, AWS knowledge.
```

Resume files:

```text
candidate1.pdf
candidate2.docx
candidate3.pdf
```

## Example Output

```text
Candidate Name      Match Score      Missing Skills
Prashant Kumar      89%              AWS
Rahul Sharma        72%              Spring Boot
Anita Singh         64%              MySQL, AWS
```

## Important Points to Remember

- Resume parsing can be difficult because PDF text formatting is sometimes messy.
- The candidate name is guessed from the first few lines of the resume.
- Email and phone are extracted using regular expressions.
- Skill matching depends on the predefined skill list in `parser.py`.
- You can improve accuracy by adding more skills to `SKILL_KEYWORDS`.
- SQLite is used for easy local setup.
- Uploaded files are stored locally inside the `uploads/` folder.
- This project is suitable for learning Flask, APIs, file upload, NLP, and database usage.

## How to Add More Skills

Open:

```text
parser.py
```

Find:

```python
SKILL_KEYWORDS = [
    "Java",
    "Python",
    "Spring Boot",
]
```

Add more skills:

```python
"C++",
"Angular",
"Oracle",
"Data Structures",
"Power BI",
```

Restart the Flask server after changing the skill list.

## Future Enhancements

- Use MySQL instead of SQLite for production use.
- Add login system for recruiters.
- Add better resume parsing using spaCy.
- Add candidate comparison charts.
- Add export to Excel or CSV.
- Add separate frontend using React.
- Add admin dashboard.
- Add more advanced ML model for semantic matching.

## Conclusion

This project demonstrates how an AI-based resume screening system can help recruiters shortlist candidates faster. It combines web development, file handling, database storage, NLP, and machine learning concepts in one complete project.
