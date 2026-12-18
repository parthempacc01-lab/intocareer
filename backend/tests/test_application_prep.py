from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Prep User", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_assisted_application_preparation():
    h1 = _auth_headers("prep1@intocareer.dev")
    client.post("/api/profile/skills", json={"skill_name": "python", "category": "language"}, headers=h1)
    job = client.post(
        "/api/jobs",
        json={"company": "Stripe", "role": "Backend Intern", "description": "Python FastAPI"},
        headers=h1,
    ).json()

    prep = client.post(f"/api/jobs/{job['id']}/prepare", headers=h1)
    assert prep.status_code == 200
    data = prep.json()
    assert data["requires_user_approval"] is True
    assert "cover_letter_draft" in data
    assert len(data["readiness_checklist"]) == 4
