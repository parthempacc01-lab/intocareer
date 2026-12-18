from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Goal User", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_career_goals_crud_and_profile_comparison():
    h1 = _auth_headers("g1@intocareer.dev")

    # Add a skill to profile
    sk = client.post("/api/profile/skills", json={"skill_name": "Python", "category": "language"}, headers=h1)
    assert sk.status_code == 201

    # Create target role
    g = client.post(
        "/api/goals",
        json={
            "target_title": "Backend Engineer",
            "work_mode": "remote",
            "experience_level": "entry",
            "preferred_technologies": ["Python", "FastAPI", "Redis"],
            "is_primary": True,
        },
        headers=h1,
    )
    assert g.status_code == 201
    goal_id = g.json()["id"]

    # Compare goal with profile
    cmp = client.get(f"/api/goals/{goal_id}/compare", headers=h1)
    assert cmp.status_code == 200
    data = cmp.json()
    assert "Python" in data["matched_technologies"]
    assert "FastAPI" in data["missing_technologies"]
    assert data["technology_coverage"] == 0.33
