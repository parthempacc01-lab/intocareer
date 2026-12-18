import re
from typing import Any, Dict, List, Optional
import httpx

from app.services.resume_extractor import normalize_skills


def extract_job_intelligence(description: str, title: str = "") -> Dict[str, Any]:
    text = f"{title}\n{description}".strip()
    lower = text.lower()
    all_skills = [s["skill_name"] for s in normalize_skills(text)]

    # Split into required vs preferred if "preferred" / "nice to have" section exists
    pref_split = re.split(r"(?:preferred|nice to have|bonus|plus)[:\s]", lower, maxsplit=1)
    if len(pref_split) == 2:
        req_skills = [s["skill_name"] for s in normalize_skills(pref_split[0])]
        pref_skills = [s["skill_name"] for s in normalize_skills(pref_split[1]) if s["skill_name"] not in req_skills]
    else:
        req_skills = all_skills
        pref_skills = []

    work_mode = "remote" if "remote" in lower else ("onsite" if "on-site" in lower or "onsite" in lower else "hybrid")
    employment_type = "internship" if "intern" in lower else ("contract" if "contract" in lower else "full_time")

    exp_level = "entry"
    if "senior" in lower or "5+ years" in lower:
        exp_level = "senior"
    elif "mid" in lower or "3+ years" in lower or "2+ years" in lower:
        exp_level = "mid"
    elif "intern" in lower:
        exp_level = "intern"

    edu_req = None
    if any(k in lower for k in ("bachelor", "b.s.", "computer science", "degree")):
        edu_req = "Bachelor's degree in Computer Science or related field"

    return {
        "required_skills": req_skills,
        "preferred_skills": pref_skills,
        "work_mode": work_mode,
        "employment_type": employment_type,
        "experience_level": exp_level,
        "education_requirements": edu_req,
    }


def search_public_jobs(
    query: str = "",
    limit: int = 10,
) -> Dict[str, Any]:
    """Query Remotive public remote jobs API. Returns empty list if unreachable (never invents fake jobs)."""
    url = "https://remotive.com/api/remote-jobs"
    params = {"search": query} if query else {}
    try:
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            jobs = resp.json().get("jobs", [])[:limit]
            results: List[Dict[str, Any]] = []
            for j in jobs:
                desc = re.sub(r"<[^>]+>", " ", j.get("description", ""))
                intel = extract_job_intelligence(desc, j.get("title", ""))
                results.append(
                    {
                        "company_name": j.get("company_name", "Unknown"),
                        "title": j.get("title", "Untitled"),
                        "location": j.get("candidate_required_location", "Remote"),
                        "work_mode": "remote",
                        "employment_type": intel["employment_type"],
                        "experience_level": intel["experience_level"],
                        "education_requirements": intel["education_requirements"],
                        "salary_info": j.get("salary") or None,
                        "description": desc[:4000],
                        "required_skills": intel["required_skills"],
                        "preferred_skills": intel["preferred_skills"],
                        "application_url": j.get("url"),
                        "source_name": "remotive_public_api",
                        "posted_at": j.get("publication_date"),
                    }
                )
            return {"source": "remotive_public_api", "available": True, "jobs": results}
    except Exception:
        return {"source": "remotive_public_api", "available": False, "jobs": []}
