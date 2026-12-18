from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Discover User", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_job_posting_intelligence_and_import():
    h1 = _auth_headers("d1@intocareer.dev")

    post_res = client.post(
        "/api/discover/postings",
        json={
            "company_name": "Stripe",
            "title": "Backend Intern",
            "description": "Seeking Backend Intern with Python, FastAPI, PostgreSQL. Nice to have: Redis, Docker.",
            "source_name": "manual_paste",
        },
        headers=h1,
    )
    assert post_res.status_code == 201
    posting = post_res.json()
    assert "python" in posting["required_skills"]
    assert "redis" in posting["preferred_skills"]
    assert posting["employment_type"] == "internship"

    imp = client.post(f"/api/discover/postings/{posting['id']}/import", headers=h1)
    assert imp.status_code == 201
    assert imp.json()["status"] == "Saved"
