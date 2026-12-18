from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Profile User", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_profile_resume_sync_and_confirmed_field_protection():
    h1 = _auth_headers("p1@intocareer.dev")

    resume_text = (
        "Summary\n"
        "Backend engineer building Python and FastAPI microservices.\n"
        "Experience\n"
        "Backend Intern at Acme Corp\n"
        "- Built REST APIs with FastAPI and PostgreSQL\n"
        "Projects\n"
        "IntoCareer: Career platform with Python, Docker, and Redis\n"
        "Education\n"
        "State University - B.S. Computer Science\n"
    )
    up = client.post(
        "/api/resumes/upload",
        data={"title": "Backend Resume"},
        files={"file": ("resume.txt", resume_text.encode("utf-8"), "text/plain")},
        headers=h1,
    )
    assert up.status_code == 201
    resume_id = up.json()["id"]

    # Sync resume to profile
    sync_res = client.post(f"/api/profile/sync-resume/{resume_id}", headers=h1)
    assert sync_res.status_code == 200
    data = sync_res.json()
    assert len(data["skills"]) >= 3
    assert len(data["experiences"]) >= 1
    assert len(data["projects"]) >= 1
    assert len(data["educations"]) >= 1

    # User manually updates & confirms summary
    patch_res = client.patch(
        "/api/profile",
        json={"summary": "User-confirmed custom summary."},
        headers=h1,
    )
    assert patch_res.status_code == 200
    assert "summary" in patch_res.json()["confirmed_fields"]

    # Re-syncing resume must NOT overwrite user-confirmed summary
    resync = client.post(f"/api/profile/sync-resume/{resume_id}", headers=h1)
    assert resync.status_code == 200
    assert resync.json()["summary"] == "User-confirmed custom summary."

    # Version history recorded
    versions = client.get("/api/profile/versions", headers=h1)
    assert versions.status_code == 200
    assert len(versions.json()) >= 3
