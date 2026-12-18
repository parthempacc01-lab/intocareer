from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.main import app
from app.services.nlp_engine import analyze_match

client = TestClient(app)


def _auth_headers(email: str):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Test User", "password": "password123"},
    )
    if res.status_code == 400:
        res = client.post("/api/auth/login", json={"email": email, "password": "password123"})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_cross_user_data_isolation():
    h1 = _auth_headers("user1@intocareer.dev")
    h2 = _auth_headers("user2@intocareer.dev")

    job = client.post(
        "/api/jobs",
        json={"company": "Acme", "role": "SWE Intern"},
        headers=h1,
    ).json()

    # User 2 cannot read, update, or delete User 1's job
    assert client.get(f"/api/jobs/{job['id']}", headers=h2).status_code == 404
    assert client.patch(f"/api/jobs/{job['id']}", json={"status": "Offer"}, headers=h2).status_code == 404
    assert client.delete(f"/api/jobs/{job['id']}", headers=h2).status_code == 404

    # User 2 cannot link a reminder to User 1's job
    rem = client.post(
        "/api/reminders",
        json={"job_id": job["id"], "title": "Follow up", "due_at": datetime.now(timezone.utc).isoformat()},
        headers=h2,
    )
    assert rem.status_code == 404

    # User 2 cannot access User 1's application events
    assert client.get(f"/api/jobs/{job['id']}/events", headers=h2).status_code == 404

    # User 1 uploads a resume; User 2 cannot list or delete it
    resume_res = client.post(
        "/api/resumes/upload",
        data={"title": "User 1 Resume"},
        files={"file": ("resume.txt", b"Python FastAPI PostgreSQL", "text/plain")},
        headers=h1,
    )
    assert resume_res.status_code == 201
    resume_id = resume_res.json()["id"]
    u2_resumes = client.get("/api/resumes", headers=h2)
    assert u2_resumes.status_code == 200
    assert all(r["id"] != resume_id for r in u2_resumes.json())
    assert client.delete(f"/api/resumes/{resume_id}", headers=h2).status_code == 404

    # User 1 creates a reminder; User 2 cannot list, update, or delete it
    u1_rem = client.post(
        "/api/reminders",
        json={"job_id": job["id"], "title": "U1 Reminder", "due_at": datetime.now(timezone.utc).isoformat()},
        headers=h1,
    )
    assert u1_rem.status_code == 201
    rem_id = u1_rem.json()["id"]
    u2_rems = client.get("/api/reminders", headers=h2)
    assert u2_rems.status_code == 200
    assert all(r["id"] != rem_id for r in u2_rems.json())
    assert client.patch(f"/api/reminders/{rem_id}", json={"is_completed": True}, headers=h2).status_code == 404
    assert client.delete(f"/api/reminders/{rem_id}", headers=h2).status_code == 404

    # User 2 cannot see User 1's notifications
    u1_notifs = client.get("/api/notifications", headers=h1).json()
    u2_notifs = client.get("/api/notifications", headers=h2).json()
    u1_notif_ids = {n["id"] for n in u1_notifs}
    assert all(n["id"] not in u1_notif_ids for n in u2_notifs)


def test_ai_matching_precision_recall_on_labeled_dataset():
    dataset = [
        {
            "resume": "Python FastAPI PostgreSQL Docker",
            "jd": "Looking for Python FastAPI PostgreSQL Kubernetes",
            "expected_matched": {"python", "fastapi", "postgresql"},
            "expected_missing": {"kubernetes"},
        },
        {
            "resume": "React TypeScript Tailwind CSS Next.js",
            "jd": "Frontend Intern with React TypeScript GraphQL",
            "expected_matched": {"react", "typescript"},
            "expected_missing": {"graphql"},
        },
    ]

    for sample in dataset:
        res = analyze_match(sample["resume"], sample["jd"])
        matched = set(res["matched_skills"])
        missing = set(res["missing_skills"])
        tp = len(matched & sample["expected_matched"])
        precision = tp / max(len(matched), 1)
        recall = tp / max(len(sample["expected_matched"]), 1)
        assert precision >= 0.9
        assert recall >= 0.9
        assert sample["expected_missing"].issubset(missing)
