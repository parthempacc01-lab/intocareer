import io
import re
from typing import Dict, List, Tuple

import numpy as np
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Curated skill taxonomy for software, AI/ML, data, and cloud roles
SKILL_TAXONOMY: List[str] = [
    "python", "java", "c++", "c#", "javascript", "typescript", "go", "rust", "sql",
    "react", "next.js", "nextjs", "node.js", "nodejs", "fastapi", "django", "flask",
    "spring boot", "express", "graphql", "rest api", "postgresql", "mysql", "mongodb",
    "redis", "elasticsearch", "pgvector", "sqlalchemy", "prisma", "docker", "kubernetes",
    "aws", "gcp", "azure", "terraform", "ci/cd", "github actions", "linux", "git",
    "machine learning", "deep learning", "nlp", "computer vision", "pytorch", "tensorflow",
    "scikit-learn", "pandas", "numpy", "langchain", "rag", "llm", "sentence transformers",
    "embeddings", "vector search", "celery", "kafka", "rabbitmq", "microservices",
    "system design", "distributed systems", "unit testing", "pytest", "playwright",
    "jest", "cypress", "tailwind css", "html", "css", "figma", "agile", "scrum",
]

_EMBEDDING_MODEL = None


def _get_embedding_model():
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is False:
        return None
    if _EMBEDDING_MODEL is None:
        try:
            from sentence_transformers import SentenceTransformer
            _EMBEDDING_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            _EMBEDDING_MODEL = False
            return None
    return _EMBEDDING_MODEL


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs).strip()


def extract_skills(text: str) -> List[str]:
    lowered = text.lower()
    found = []
    for skill in SKILL_TAXONOMY:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lowered):
            found.append(skill)
    return sorted(set(found))


def compute_semantic_similarity(text_a: str, text_b: str) -> float:
    if not text_a.strip() or not text_b.strip():
        return 0.0

    model = _get_embedding_model()
    if model is not None:
        embeddings = model.encode([text_a, text_b], normalize_embeddings=True)
        sim = float(np.dot(embeddings[0], embeddings[1]))
        return max(0.0, min(1.0, sim))

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf = vectorizer.fit_transform([text_a, text_b])
    sim = float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
    return max(0.0, min(1.0, sim))


def _find_snippet(text: str, keyword: str) -> str:
    sentences = re.split(r"(?<=[.!?\n])\s+", text.strip())
    kw_lower = keyword.lower()
    for sentence in sentences:
        if kw_lower in sentence.lower():
            clean = " ".join(sentence.split())
            return clean[:220] + ("..." if len(clean) > 220 else "")
    return ""


def analyze_match(resume_text: str, job_description: str) -> Dict:
    resume_skills = set(extract_skills(resume_text))
    jd_skills = set(extract_skills(job_description))

    matched_skills = sorted(resume_skills & jd_skills)
    missing_skills = sorted(jd_skills - resume_skills)

    skill_coverage = (
        len(matched_skills) / len(jd_skills) if jd_skills else 1.0
    )
    semantic_sim = compute_semantic_similarity(resume_text, job_description)
    overall_score = round((0.55 * skill_coverage + 0.45 * semantic_sim) * 100, 1)

    evidence = []
    for skill in matched_skills[:10]:
        evidence.append({
            "skill": skill,
            "resume_snippet": _find_snippet(resume_text, skill) or f"Found '{skill}' in resume.",
            "jd_snippet": _find_snippet(job_description, skill) or f"Required '{skill}' in job description.",
        })

    recommendations = []
    if missing_skills:
        top_missing = ", ".join(missing_skills[:5])
        recommendations.append(
            f"Add concrete project or internship bullets demonstrating: {top_missing}."
        )
    if semantic_sim < 0.45:
        recommendations.append(
            "Mirror key domain terminology and action verbs from the job description in your resume summary and experience bullets."
        )
    if not recommendations:
        recommendations.append(
            "Strong alignment! Quantify your impact (latency, throughput, users, or accuracy) to stand out further."
        )

    return {
        "overall_score": overall_score,
        "semantic_similarity": round(semantic_sim * 100, 1),
        "skill_coverage": round(skill_coverage * 100, 1),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "evidence": evidence,
        "recommendations": recommendations,
    }
