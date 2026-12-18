from fastapi.testclient import TestClient

from app.main import app
from app.services.job_sources import ManualLinkProvider

client = TestClient(app)


def _auth_headers(email: str) -> dict:
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Phase 3 User", "password": "StrongPassword123!"},
    )
    assert res.status_code == 201, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_manual_link_provider_and_saved_search_alerts():
    provider = ManualLinkProvider()
    parsed = provider.parse_link("https://jobs.stripe.com/roles/backend-intern")
    assert parsed["source_name"] == "manual_link"
    assert parsed["title"] == "Backend Intern"

    headers = _auth_headers("alerts_p3@example.com")
    # Save a job posting
    p = client.post(
        "/api/discover/postings",
        json={
            "company_name": "Stripe",
            "title": "Backend Intern",
            "location": "Remote",
            "work_mode": "remote",
            "employment_type": "internship",
            "description": "Python FastAPI",
        },
        headers=headers,
    )
    assert p.status_code == 201

    # Save a matching search
    s = client.post(
        "/api/phase3/saved-searches",
        json={"name": "Remote Backend", "role": "Backend", "work_mode": "remote"},
        headers=headers,
    )
    assert s.status_code == 201

    # Run alert matching
    m = client.post("/api/phase3/saved-searches/match", headers=headers)
    assert m.status_code == 200
    assert m.json()["matches_found"] >= 1


def test_ics_export_company_research_json_export_and_account_deletion():
    user_a = _auth_headers("usera_p3@example.com")
    user_b = _auth_headers("userb_p3@example.com")

    # Company research + cross-user isolation
    cr = client.post(
        "/api/phase3/company-research",
        json={"company_name": "Vercel", "industry": "Cloud", "recruiter_notes": "Private note"},
        headers=user_a,
    )
    assert cr.status_code == 201
    cr_id = cr.json()["id"]
    assert client.delete(f"/api/phase3/company-research/{cr_id}", headers=user_b).status_code == 404

    # ICS export
    ics = client.get("/api/phase3/calendar/ics", headers=user_a)
    assert ics.status_code == 200
    assert "BEGIN:VCALENDAR" in ics.text

    # JSON export
    exp = client.get("/api/phase3/export/json", headers=user_a)
    assert exp.status_code == 200
    assert exp.json()["user"]["email"] == "usera_p3@example.com"

    # Account deletion requires confirmation == 'DELETE'
    bad_del = client.request("DELETE", "/api/phase3/account", json={"confirmation": "NO"}, headers=user_a)
    assert bad_del.status_code == 400

    ok_del = client.request("DELETE", "/api/phase3/account", json={"confirmation": "DELETE"}, headers=user_a)
    assert ok_del.status_code == 200
    assert ok_del.json()["status"] == "account_deleted"

    # Subsequent /me fails
    assert client.get("/api/auth/me", headers=user_a).status_code == 401
