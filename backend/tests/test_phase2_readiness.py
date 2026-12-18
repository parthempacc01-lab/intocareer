from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers(email: str) -> dict:
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Readiness User", "password": "StrongPassword123!"},
    )
    assert res.status_code == 201, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_eligibility_check_states_and_disclaimer():
    headers = _auth_headers("elig@example.com")

    # Missing profile info -> Possibly eligible / missing information
    res1 = client.post(
        "/api/readiness/eligibility/check",
        json={"allowed_graduation_years": [2026], "min_cgpa_or_percentage": 7.5},
        headers=headers,
    )
    assert res1.status_code == 200
    assert res1.json()["status"] == "Possibly eligible / missing information"
    assert "not an employer decision" in res1.json()["disclaimer"].lower()

    # Save profile -> Eligible
    up = client.put(
        "/api/readiness/eligibility/profile",
        json={
            "graduation_year": 2026,
            "degree": "B.Tech",
            "branch": "Computer Science",
            "cgpa_or_percentage": 8.4,
            "active_backlogs": 0,
            "preferred_locations": ["Bengaluru", "Remote"],
            "work_modes": ["hybrid", "remote"],
            "experience_years": 1.0,
        },
        headers=headers,
    )
    assert up.status_code == 200

    res2 = client.post(
        "/api/readiness/eligibility/check",
        json={
            "allowed_graduation_years": [2026],
            "allowed_degrees": ["B.Tech"],
            "allowed_branches": ["Computer Science"],
            "min_cgpa_or_percentage": 7.5,
            "max_active_backlogs": 0,
            "required_work_mode": "remote",
        },
        headers=headers,
    )
    assert res2.status_code == 200
    assert res2.json()["status"] == "Eligible"

    # Higher CGPA requirement -> Not eligible
    res3 = client.post(
        "/api/readiness/eligibility/check",
        json={"min_cgpa_or_percentage": 9.0},
        headers=headers,
    )
    assert res3.status_code == 200
    assert res3.json()["status"] == "Not eligible"


def test_prep_company_checklist_offers_and_cross_user_isolation():
    user_a = _auth_headers("usera_p2@example.com")
    user_b = _auth_headers("userb_p2@example.com")

    # Validation check: invalid prep category
    bad_prep = client.post(
        "/api/readiness/prep",
        json={"category": "InvalidCat", "title": "Test"},
        headers=user_a,
    )
    assert bad_prep.status_code == 422

    # Create prep item as user A
    prep = client.post(
        "/api/readiness/prep",
        json={"category": "DSA", "title": "Graphs & DP", "progress_percent": 40},
        headers=user_a,
    )
    assert prep.status_code == 201
    prep_id = prep.json()["id"]

    # User B cannot update or delete User A's prep item
    assert client.patch(f"/api/readiness/prep/{prep_id}", json={"is_completed": True}, headers=user_b).status_code == 404
    assert client.delete(f"/api/readiness/prep/{prep_id}", headers=user_b).status_code == 404

    # Company plan, checklist, and offer comparison
    plan = client.post(
        "/api/readiness/company-plans",
        json={"company_name": "Google", "target_role": "SWE Intern", "topics": ["Trees", "System Design"]},
        headers=user_a,
    )
    assert plan.status_code == 201

    chk = client.post(
        "/api/readiness/checklists",
        json={"category": "resume", "label": "Tailored 1-page resume"},
        headers=user_a,
    )
    assert chk.status_code == 201

    offer = client.post(
        "/api/readiness/offers",
        json={"company": "Acme", "role": "SWE Intern", "salary_or_stipend": "$45/hr", "work_mode": "remote"},
        headers=user_a,
    )
    assert offer.status_code == 201
    assert len(client.get("/api/readiness/offers", headers=user_b).json()) == 0
