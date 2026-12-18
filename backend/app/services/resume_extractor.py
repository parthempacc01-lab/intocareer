import io
import re
import zipfile
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Tuple

from pypdf import PdfReader

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None


SKILL_TAXONOMY: Dict[str, Tuple[str, List[str]]] = {
    "python": ("language", ["py", "python3"]),
    "typescript": ("language", ["ts"]),
    "javascript": ("language", ["js", "ecmascript"]),
    "java": ("language", []),
    "go": ("language", ["golang"]),
    "rust": ("language", []),
    "c++": ("language", ["cpp"]),
    "sql": ("language", []),
    "fastapi": ("framework_tool", []),
    "django": ("framework_tool", []),
    "flask": ("framework_tool", []),
    "react": ("framework_tool", ["reactjs", "react.js"]),
    "next.js": ("framework_tool", ["nextjs"]),
    "node.js": ("framework_tool", ["nodejs"]),
    "tailwind css": ("framework_tool", ["tailwindcss", "tailwind"]),
    "postgresql": ("framework_tool", ["postgres", "psql"]),
    "redis": ("framework_tool", []),
    "docker": ("framework_tool", []),
    "kubernetes": ("framework_tool", ["k8s"]),
    "aws": ("framework_tool", ["amazon web services"]),
    "gcp": ("framework_tool", ["google cloud"]),
    "git": ("framework_tool", []),
    "celery": ("framework_tool", []),
    "graphql": ("technical", []),
    "rest api": ("technical", ["restful", "rest apis"]),
    "distributed systems": ("technical", []),
    "microservices": ("technical", []),
    "system design": ("technical", []),
    "machine learning": ("technical", ["ml"]),
    "nlp": ("technical", ["natural language processing"]),
    "ci/cd": ("technical", ["cicd"]),
    "communication": ("soft", []),
    "leadership": ("soft", []),
    "problem solving": ("soft", []),
    "teamwork": ("soft", ["collaboration"]),
}


def extract_text_from_file(filename: str, content: bytes) -> str:
    lower = (filename or "").lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if lower.endswith(".docx"):
        if DocxDocument is not None:
            doc = DocxDocument(io.BytesIO(content))
            return "\n".join(p.text for p in doc.paragraphs if p.text.strip()).strip()
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            xml_bytes = zf.read("word/document.xml")
            root = ET.fromstring(xml_bytes)
            texts = [el.text for el in root.iter() if el.tag.endswith("}t") and el.text]
            return " ".join(texts).strip()
    return content.decode("utf-8", errors="ignore").strip()


def normalize_skills(text: str) -> List[Dict[str, Any]]:
    lower = text.lower()
    found: List[Dict[str, Any]] = []
    seen = set()

    for canonical, (category, aliases) in SKILL_TAXONOMY.items():
        candidates = [canonical] + aliases
        matched = False
        for term in candidates:
            pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
            if re.search(pattern, lower):
                matched = True
                break
        if matched and canonical not in seen:
            seen.add(canonical)
            found.append(
                {
                    "skill_name": canonical,
                    "canonical_name": canonical,
                    "category": category,
                    "confidence": 0.9 if canonical in lower else 0.8,
                }
            )
    return found


def _split_sections(text: str) -> Dict[str, List[str]]:
    headers = {
        "summary": ("summary", "profile", "objective", "about"),
        "experience": ("experience", "work experience", "employment", "internships"),
        "education": ("education", "academic"),
        "projects": ("projects", "personal projects", "key projects"),
        "certifications": ("certifications", "licenses", "certificates"),
        "achievements": ("achievements", "awards", "honors"),
    }
    sections: Dict[str, List[str]] = {k: [] for k in headers}
    current = "summary"

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        clean_header = re.sub(r"[:\-–]+$", "", line.lower()).strip()
        matched_section = None
        for sec, keys in headers.items():
            if clean_header in keys:
                matched_section = sec
                break
        if matched_section:
            current = matched_section
            continue
        sections[current].append(line)

    return sections


def parse_resume_structured(text: str) -> Dict[str, Any]:
    sections = _split_sections(text)
    skills = normalize_skills(text)

    summary_lines = sections["summary"][:4]
    summary = " ".join(summary_lines).strip() if summary_lines else None

    experiences: List[Dict[str, Any]] = []
    for line in sections["experience"]:
        if " at " in line.lower() or " - " in line or "|" in line:
            parts = re.split(r"\s+(?:at|\-|\|)\s+", line, maxsplit=1, flags=re.IGNORECASE)
            title = parts[0].strip()[:255]
            company = parts[1].strip()[:255] if len(parts) > 1 else "Unknown"
            experiences.append(
                {
                    "title": title,
                    "company": company,
                    "description": line,
                    "highlights": [],
                    "confidence": 0.78,
                }
            )
        elif experiences:
            experiences[-1]["highlights"].append(line.lstrip("•-* "))

    educations: List[Dict[str, Any]] = []
    for line in sections["education"]:
        if any(k in line.lower() for k in ("university", "college", "institute", "b.s", "b.tech", "m.s", "bachelor", "master")):
            educations.append(
                {
                    "institution": line[:255],
                    "degree": None,
                    "field_of_study": None,
                    "confidence": 0.75,
                }
            )

    projects: List[Dict[str, Any]] = []
    for line in sections["projects"]:
        if line.startswith(("•", "-", "*")) and projects:
            projects[-1]["highlights"].append(line.lstrip("•-* "))
        else:
            proj_skills = [s["skill_name"] for s in normalize_skills(line)]
            projects.append(
                {
                    "name": line.split(":")[0].strip()[:255],
                    "description": line,
                    "technologies": proj_skills,
                    "highlights": [],
                    "confidence": 0.76,
                }
            )

    certifications = [l.lstrip("•-* ") for l in sections["certifications"]]
    achievements = [l.lstrip("•-* ") for l in sections["achievements"]]

    confidence_scores = {
        "summary": 0.85 if summary else 0.0,
        "experience": 0.78 if experiences else 0.0,
        "education": 0.75 if educations else 0.0,
        "projects": 0.76 if projects else 0.0,
        "skills": 0.9 if skills else 0.0,
    }

    return {
        "summary": summary,
        "experiences": experiences,
        "educations": educations,
        "projects": projects,
        "skills": skills,
        "certifications": certifications,
        "achievements": achievements,
        "confidence_scores": confidence_scores,
    }
