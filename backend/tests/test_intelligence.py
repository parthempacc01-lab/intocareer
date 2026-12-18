from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Intel User", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_opportunity_scoring_and_position_delta():
    h1 = _auth_headers("intel1@intocareer.dev")

    client.post("/api/profile/skills", json={"skill_name": "python", "category": "language"}, headers=h1)
    client.post("/api/profile/skills", json={"skill_name": "fastapi", "category": "framework_tool"}, headers=h1)

    post_res = client.post(
        "/api/discover/postings",
        json={
            "company_name": "Acme",
            "title": "Backend Engineer",
            "description": "Requires Python, FastAPI, PostgreSQL, Redis.",
        },
        headers=h1,
    )
    posting_id = post_res.json()["id"]

    opp = client.post(f"/api/intelligence/opportunity/{posting_id}", headers=h1)
    assert opp.status_code == 201
    data = opp.json()
    assert "python" in data["strong_matches"]
    assert "redis" in data["missing_skills"]
    assert "methodology" in data

    goal = client.post(
        "/api/goals",
        json={"target_title": "Backend Engineer", "preferred_technologies": ["Python", "FastAPI", "Kubernetes"]},
        headers=h1,
    ).json()

    delta = client.post(f"/api/intelligence/position-delta/{goal['id']}", headers=h1)
    assert delta.status_code == 201
    assert any(g["skill_name"] == "Kubernetes" for g in delta.json()["gaps"])
