from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _signup_and_headers(email="student@intocareer.dev"):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Alex Chen", "password": "password123"},
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_auth_and_job_kanban_crud():
    headers = _signup_and_headers()

    # Create job
    create_res = client.post(
        "/api/jobs",
        json={
            "company": "Stripe",
            "role": "Software Engineer Intern",
            "status": "Saved",
            "description": "Looking for Python, FastAPI, PostgreSQL, and React experience.",
        },
        headers=headers,
    )
    assert create_res.status_code == 201
    job_id = create_res.json()["id"]

    # Move job on Kanban board
    patch_res = client.patch(
        f"/api/jobs/{job_id}",
        json={"status": "Interview", "position": 1},
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "Interview"


def test_resume_upload_matching_interview_and_analytics():
    headers = _signup_and_headers("ml@intocareer.dev")

    # Upload TXT resume
    resume_text = (
        "Alex Chen - CS Student\n"
        "Skills: Python, FastAPI, PostgreSQL, Docker, React, TypeScript.\n"
        "Built a distributed task queue using Python and Redis."
    )
    upload_res = client.post(
        "/api/resumes/upload",
        data={"title": "SWE Intern Resume v1"},
        files={"file": ("resume.txt", resume_text.encode("utf-8"), "text/plain")},
        headers=headers,
    )
    assert upload_res.status_code == 201
    resume_id = upload_res.json()["id"]
    assert "python" in upload_res.json()["extracted_skills"]

    # Run semantic + skill-gap match
    match_res = client.post(
        "/api/match",
        json={
            "resume_id": resume_id,
            "job_description": "Seeking SWE Intern with Python, FastAPI, Kubernetes, and AWS.",
        },
        headers=headers,
    )
    assert match_res.status_code == 201
    data = match_res.json()
    assert "python" in data["matched_skills"]
    assert "kubernetes" in data["missing_skills"]
    assert data["overall_score"] > 0

    # Generate interview & evaluate answer
    gen_res = client.post(
        "/api/interviews/generate",
        json={"resume_id": resume_id, "job_description": "Python FastAPI backend intern"},
        headers=headers,
    )
    assert gen_res.status_code == 201
    session = gen_res.json()
    q_id = session["questions"][0]["id"]

    eval_res = client.post(
        "/api/interviews/evaluate",
        json={
            "session_id": session["id"],
            "question_id": q_id,
            "answer": "In my internship I used Python and FastAPI to build a concrete example with measurable outcome, reducing p95 latency by 40% after weighing trade-offs.",
        },
        headers=headers,
    )
    assert eval_res.status_code == 200
    assert len(eval_res.json()["evaluations"]) == 1

    # Analytics dashboard
    analytics_res = client.get("/api/analytics/dashboard", headers=headers)
    assert analytics_res.status_code == 200
    assert "top_missing_skills" in analytics_res.json()
