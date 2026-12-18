from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Health User", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_career_health_observable_indicators():
    h1 = _auth_headers("ch1@intocareer.dev")
    client.post("/api/profile/skills", json={"skill_name": "python", "category": "language"}, headers=h1)
    client.post(
        "/api/goals",
        json={"target_title": "Backend Engineer", "preferred_technologies": ["python", "fastapi"], "is_primary": True},
        headers=h1,
    )

    res = client.get("/api/analytics/career-health", headers=h1)
    assert res.status_code == 200
    data = res.json()
    assert "overall_health" in data
    keys = {i["key"] for i in data["indicators"]}
    assert keys == {
        "skill_coverage",
        "project_readiness",
        "resume_completeness",
        "interview_preparation",
        "application_activity",
        "career_goal_progress",
    }
    skill_ind = next(i for i in data["indicators"] if i["key"] == "skill_coverage")
    assert skill_ind["score"] == 50.0
