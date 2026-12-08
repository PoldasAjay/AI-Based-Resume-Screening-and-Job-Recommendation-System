import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = [
    "python", "java", "javascript", "c", "c++", "sql", "mysql", "sqlite",
    "html", "css", "react", "node.js", "flask", "django", "streamlit",
    "pandas", "numpy", "matplotlib", "seaborn", "power bi", "excel",
    "machine learning", "deep learning", "nlp", "data analysis",
    "scikit-learn", "git", "github", "aws", "azure", "docker"
]

def extract_skills(text: str):
    source = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9+#.])" + re.escape(skill) + r"(?![a-z0-9+#.])"
        if re.search(pattern, source):
            found.append(skill)
    return sorted(set(found))

def calculate_match(resume_text: str, job_description: str, required_skills: str):
    resume_skills = set(extract_skills(resume_text))
    requirements = {x.strip().lower() for x in required_skills.split(",") if x.strip()}
    if requirements:
        skill_score = 100 * len(resume_skills & requirements) / len(requirements)
    else:
        skill_score = 0.0
    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform([resume_text, job_description])
        similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except ValueError:
        similarity = 0.0
    total = round(0.7 * skill_score + 0.3 * similarity, 2)
    return total, sorted(resume_skills), sorted(resume_skills & requirements)
