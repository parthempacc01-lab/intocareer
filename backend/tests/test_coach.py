from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Coach User", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_coach_ask_grounded_and_uncertainty():
    h1 = _auth_headers("coach1@intocareer.dev")
    client.post("/api/profile/skills", json={"skill_name": "python", "category": "language"}, headers=h1)
    client.post(
        "/api/goals",
        json={"target_title": "Backend Intern", "preferred_technologies": ["python", "redis"], "is_primary": True},
        headers=h1,
    )

    res = client.post(
        "/api/coach/ask",
        json={"question": "Which skills am I missing for backend internships?"},
        headers=h1,
    )
    assert res.status_code == 201
    data = res.json()
    assert "redis" in data["message"]["content"].lower()
    assert len(data["message"]["evidence"]) >= 1
